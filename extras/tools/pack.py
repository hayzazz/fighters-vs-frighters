"""art/ -> sprites/. Cuts every frame out of the master sheets, trims the empty space around it, keeps identical frames once and packs them tightly:
one file per fighter, per enemy and per stage, and one for the effects, so the game only ever holds what the current stage needs.
    python3 extras/tools/pack.py"""
import json, os, sys
from multiprocessing import Pool
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sheets

ORDER = (1, 2, 3, 4, 9, 5, 10, 6, 7, 8, 11, 12, 13, 14, 16, 15)      # which scenery (tools/r3d/stages.py: stage1 ... stage10) is which stage of the game
SPR = os.path.join(os.path.dirname(os.path.dirname(sheets.ART)), 'sprites')
SMALL = ('bat', 'dog', 'wolf', 'frog', 'frankhand')      # little creatures that turn up everywhere travel with the effects
WITH = {'labgear': 'jasper', 'flasks_v': 'jasper_v', 'jackson_ride': 'jackson', 'jackson_ride_v': 'jackson_v', 'jacques_free': 'jacques', 'john_free': 'john', 'john_free_v': 'john_v', 'swordfly': 'john', 'swordfly_v': 'john_v', 'swordgold': 'john_gold', 'swordgold_v': 'john_gold_v', 'jacques_free_v': 'jacques_v', 'anchorfly': 'jacques', 'anchorfly_v': 'jacques_v', 'joltbolt': 'jupiter', 'joltstrike': 'jupiter', 'joltbeam': 'jupiter', 'joltburst': 'jupiter', 'joltbolt_v': 'jupiter_v', 'joltstrike_v': 'jupiter_v', 'joltbeam_v': 'jupiter_v', 'joltburst_v': 'jupiter_v', 'shuriken': 'juno', 'kunai': 'juno', 'kunaiground': 'juno', 'redpoof': 'juno', 'angel': 'jerome', 'angel_spear': 'jerome', 'holybolt': 'jerome', 'tornado': 'jones', 'sigil': 'jerome', 'sanctum': 'jerome', 'vbat': 'jracula', 'vbat_v': 'jracula_v', 'dynamite': 'jane_v', 'wolf_v': 'jaggy_v', 'lavawave': 'jragon', 'sai': 'juno_v', 'saiground': 'juno_v', 'angel_v': 'angel_bow_v', 'angel_spear_v': 'angel_bow_v', 'angelarrow': 'angel_bow_v'}
BOSS = {'infestedlash': 'infested', 'wormtrack': 'sandworm', 'wormhole': 'sandworm', 'comstretch': 'commander', 'cosmicbolt': 'commander', 'cutlery': 'butler', 'crockery': 'butler', 'winepool': 'butler', 'rootgrab': 'stump', 'firetrail': 'magma', 'jackbite': 'jackbox', 'jknife': 'jester', 'doll2': 'doll', 'dollarm': 'doll', 'showman': 'doll', 'shieldfly': 'baron', 'inkball': 'octopus', 'twigarm': 'jack', 'twigseg': 'jack', 'leadball': 'pirate_gunner', 'slime_m': 'slime_l', 'slime_s': 'slime_l', 'oldcoffin': 'zombie_boss', 'bigbone': 'zombie_boss', 'gust': 'werewolf_boss', 'ankhfall': 'pharaoh_boss', 'oldman': 'werewolf_boss', 'halfwolf': 'werewolf_boss', 'blackcoffin': 'vampire_boss', 'torrent': 'abyss_boss', 'tidewave': 'abyss_boss', 'meteor': 'dragon_boss'}      # and what a boss brings with him travels in his      # things only one fighter ever uses travel in his file


GROUP = lambda n: None if n == 'shine_b' else ('jasper_v' if n.endswith('_v') else 'jasper') if n.startswith('jflask_') else WITH.get(n) or {'_g': 'jragon_v', '_r': 'jerome_v', '_b': 'john_gold_v', '_p': 'juno_v'}.get(n[-2:])      # effects in the colours of a second look travel with it (the blue light belongs to two of them, John and Jane, so it stays with the effects)
def names(folder): return sorted(f[:-5] for f in os.listdir(os.path.join(sheets.ART, folder)) if f.endswith('.json') and not f.startswith('props_') and not f.endswith('_half.json'))


def skyline(sizes, W):
    """bottom-left skyline packing: [(w, h)] -> [(x, y)], height"""
    sky = [(0, 0, W)]; pos = [None] * len(sizes); H = 0
    for k in sorted(range(len(sizes)), key=lambda k: (-sizes[k][1], -sizes[k][0])):
        w, h = sizes[k]; best = None
        for i in range(len(sky)):
            x = sky[i][0]
            if x + w > W: break
            y, j, rest = 0, i, w
            while rest > 0: y = max(y, sky[j][1]); rest -= sky[j][2]; j += 1
            if best is None or (y + h, x) < (best[1] + h, best[0]): best = (x, y)
        x, y = best; pos[k] = best; H = max(H, y + h); new = []
        for a, b, c in sky:      # raise the skyline under the new piece
            if a + c <= x or a >= x + w: new.append((a, b, c)); continue
            if a < x: new.append((a, b, x - a))
            if a + c > x + w: new.append((x + w, b, a + c - x - w))
        new.append((x, y + h, w)); new.sort(); sky = []
        for s in new:
            if sky and sky[-1][1] == s[1]: sky[-1] = (sky[-1][0], s[1], sky[-1][2] + s[2])
            else: sky.append(s)
    return pos, H


def pack(name, cuts):
    """cuts: [(key, image)]. Writes sprites/<name>.webp and returns {key: [x, y, w, h, ox, oy]}; ox, oy = where the trimmed piece sat in its frame"""
    uniq, rect = {}, {}; ims = []
    for key, im in cuts:
        bb = im.getchannel('A').getbbox() or (0, 0, 1, 1); c = im.crop(bb); h = (c.size, c.tobytes())
        if h not in uniq: uniq[h] = len(ims); ims.append(c)
        rect[key] = (uniq[h], bb[0], bb[1])
    sizes = [(c.width + 1, c.height + 1) for c in ims]; area = sum(w * h for w, h in sizes); best = None      # 1 px between neighbours
    for k in range(12):
        W = min(4096, max(max(w for w, _ in sizes), int(area ** .5 * (.8 + k * .07)))); pos, H = skyline(sizes, W)
        if H <= 4096 and (best is None or W * H < best[0]): best = (W * H, W, H, pos)
    _, W, H, pos = best; at = Image.new('RGBA', (W, H))
    for c, p in zip(ims, pos): at.paste(c, p)
    at.save(os.path.join(SPR, name + '.webp'), lossless=True, quality=100, method=4)
    return ['sprites/%s.webp' % name, W, H], {k: [*pos[i], ims[i].width, ims[i].height, ox, oy] for k, (i, ox, oy) in rect.items()}


def job(t):      # one file: cut, pack, describe
    g, members = t; cuts, spr = [], {}; num = lambda v: round(v, 2) if isinstance(v, float) else v
    for folder, n in members:
        m, fr = sheets.load(folder, n); spr[n] = dict(a=g, w=m['w'], h=m['h'], ax=num(m['ax']), ay=num(m['ay']), res=m['res'], **{k: m[k] for k in ('sf', 'body', 'hit', 'hands', 'eyes', 'weapon', 'mouth') if m.get(k)}, anims={a: dict(frames=c, fps=fps, loop=bool(lp), f=[]) for a, c, fps, lp in m['rows']})
        cuts += [((n, a, i), im) for a, ims in fr.items() for i, im in enumerate(ims)]
    at, rect = pack(g, cuts)
    for (n, a, i), r in rect.items(): spr[n]['anims'][a]['f'] += r
    return g, at, spr


def main():
    os.makedirs(SPR, exist_ok=True); [os.remove(os.path.join(SPR, f)) for f in os.listdir(SPR)]
    groups = [(n, [('fighters', n)] + [(f, k) for f in ('fighters', 'enemies', 'effects') for k in names(f) if GROUP(k) == n]) for n in names('fighters') if not GROUP(n)] + [(n, [('enemies', n)] + [(f, k) for k, g in BOSS.items() if g == n for f in ('enemies', 'effects') if k in names(f)]) for n in names('enemies') if n not in SMALL and n not in BOSS and not GROUP(n)] + [('effects', [('effects', n) for n in names('effects') if not GROUP(n) and n not in BOSS] + [('enemies', n) for n in names('enemies') if n in SMALL])] + [(g, [(g, n) for n in names(g)]) for g in ('map', 'road', 'camp')]
    atlas, spr, props = {}, {}, {}
    with Pool(min(6, os.cpu_count() or 1)) as pool:
        for g, at, s in pool.imap(job, groups): atlas[g] = at; spr.update(s)
    d = os.path.join(sheets.ART, 'stages')
    for slot, s in enumerate(ORDER, 1):      # s = the number the scenery was drawn under
        P = json.load(open(os.path.join(d, 'props_%d.json' % s))); g = 'stage%d' % slot; op = lambda n: Image.open(os.path.join(d, n + '.png')).convert('RGBA'); cuts = [((k, 0), op('bg_%s_%d' % (k, s))) for k in ('far', 'back', 'mid', 'ground')]
        for p in P:
            im = op(p['s']); c = p.pop('cols', None) or p['n']; p['s'] = p['s'][len('bg_prop_%d_' % s):]; cuts += [((p['s'], i), im.crop((i % c * p['w'], i // c * p['h'], (i % c + 1) * p['w'], (i // c + 1) * p['h']))) for i in range(p['n'])]
        atlas[g], rect = pack(g, cuts); props[slot] = dict(pics={k: rect[k, 0] for k in ('far', 'back', 'mid', 'ground')}, props=[dict(p, f=[v for i in range(p['n']) for v in rect[p['s'], i]]) for p in P])
    J = lambda o: json.dumps(o, separators=(',', ':'))
    with open(os.path.join(SPR, 'layouts.js'), 'w') as fh:
        fh.write('// Written by tools/pack.py from the master sheets in art/. Do not edit by hand.\n'
                 '// ATLAS: name -> [file, width, height].  SPRITES: a = atlas, w h = frame size, ax ay = the point that stands on the floor, res = pixels per game unit, body = body box, hit = reach of each blow, hands = where the hands are in each frame (far x y, near x y),\n'
                 '//   anims: f = for every frame [x, y, w, h in the atlas, then where that piece sits inside the frame].\n'
                 '// STAGE_ART: the four scenery layers of each stage and its moving pieces: layer = which scenery layer it belongs to, at = where it stands [x, y, phase], ax ay = its foot,\n'
                 '//   extras: vx drift, flick (failing light), blink, fly, roll, fall, blow, glow [colour, radius, strength], beam, a = opacity.\n'
                 'window.ATLAS = ' + J(atlas) + ';\nwindow.SPRITES = {\n' + ',\n'.join('%s:%s' % (J(k), J(v)) for k, v in spr.items()) + '\n};\nwindow.STAGE_ART = {\n' + ',\n'.join('%d:%s' % (k, J(v)) for k, v in props.items()) + '\n};\n')
    size = sum(os.path.getsize(os.path.join(SPR, f)) for f in os.listdir(SPR)); print('%d sprites in %d files, %.2f MB; unpacked in memory: %.0f MB for everything' % (len(spr), len(atlas), size / 1e6, sum(a[1] * a[2] * 4 for a in atlas.values()) / 1e6)); return atlas


if __name__ == '__main__': main()
