"""The tidal wave of the Stage 5 boss and Jragon's lava wave, in the same fine pixels as the fighters.
A wave is a height map: u = along the way it runs (the crest is near CREST, it runs to the right), z = across the street. It is painted line by line from the back of the street to the front, so nearer water hides what is behind it.
Then it is cut into bands of the street (rows b0 ... in the sheet), each holding exactly the pixels that belong to it. The game draws the bands between the fighters, so everybody stands IN the wave.
    python3 waves.py [tidewave lavawave]        then python3 ../pack.py   (the green lava wave, lavawave_g, is made along with it)"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sheets

W, CREST, Z0, Z1, BANDS, N, TILE = 500, 392, 340, 616, 14, 8, 192      # Z0 .. Z1 = the depth it covers, in game units (the street is 352 - 508, the screen ends at 540: the last bands only show the heads of the water)
rng = np.random.default_rng(5)


def noise(su, sz, seed):
    """smooth noise, about -1 .. 1, that repeats every TILE px along u. su, sz = size of its blobs"""
    r = np.random.default_rng(seed).normal(size=(512, TILE)); fu = np.fft.fftfreq(TILE)[None] * su * 2.2; fz = np.fft.fftfreq(512)[:, None] * sz * 2.2
    a = np.fft.ifft2(np.fft.fft2(r) * np.exp(-(fu ** 2 + fz ** 2) * 4)).real; return np.clip(a / a.std() / 1.8, -1.6, 1.6)
def at(n, u, z): return n[int(z) % 512, np.floor(u).astype(int) % TILE]
def hexa(p): return np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in p], float)


def paint(kind, f, n):
    """-> colour (H, W, 3), alpha (H, W), band (H, W); y = 0 is Z0 - 120"""
    lava = kind == 'lavawave'; H = 322; col = np.zeros((H, W, 3)); al = np.zeros((H, W)); own = np.full((H, W), -1); u = np.arange(W).astype(float); ph = f / N * 2 * np.pi; roll = f / N * TILE; top = 84 if lava else 70
    ramp = hexa(('#1d0808', '#3a0f0c', '#64160c', '#92240e', '#c23a10', '#ea5a14', '#ff8620', '#ffb436', '#ffdc6a', '#fff6c4') if lava else ('#0f2a30', '#163a3f', '#1f4e51', '#2c6463', '#3f7f79', '#5a9c90', '#82bba9', '#b0d8c6', '#d9efe2', '#f7fdf8'))
    for z in range(Z0, Z1):
        zz = z - Z0; c = CREST + 13 * np.interp(zz, np.arange(512), n['edge'][:, (f * 6) % TILE]) + 6 * np.sin(zz * .06 + ph); d = u - c      # the crest is no straight line
        k = np.clip(1 + d / CREST, 0, 1); swell = at(n['big'], u + roll * .5, zz); h = 7 + (top - 9) * k ** 3.3 + swell * (3 + 3 * k); face = np.clip((d - 7) / 40, 0, 1); h = np.where(d > 7, (top + 2 + swell * 5) * (1 - face ** 1.35) + 3, h)
        fine = at(n['fine'], u + roll, zz); lace = 1 - np.abs(at(n['lace'], u + roll, zz)) * 2.6; streak = at(n['streak'], u + roll, zz); blob = at(n['blob'], u + roll, zz)
        if not lava:
            s = 2.0 + 2.6 * k ** 2 + .9 * swell + .7 * streak                                               # the back: deep water, lighter up the slope, long streaks
            s = np.where(lace > 1.02 - .62 * k ** 2.2, s + 2.2 + 2.0 * k, s)                                # a net of old foam, thicker towards the crest
            s = np.where(d > -26 + 13 * blob, 7.2 + 1.2 * fine, s); s = np.where(d > -9 + 7 * blob, 9.2 + .5 * fine, s)
            fr = 1.6 + 3.8 * np.sin(np.clip(face, 0, 1) * np.pi) * .7 + 1.1 * at(n['drip'], u, zz + f * 9); s = np.where(d > 8 + 7 * at(n['drip'], u, zz), fr, s)      # under the lip it is dark, then the light shines through
            s = np.where(d > 34 + 10 * blob + 4 * fine, 8.3 + 1.3 * fine, s); end = 52 + 9 * blob + 5 * fine                                                   # white water at its foot
        else:
            s = 2.6 + 3.8 * k ** 2 + 1.0 * swell + .8 * streak; plate = at(n['plate'], u + roll, zz) + .35 * fine; thr = .02 + 1.2 * k ** 2.4                      # melt, with plates of crust riding on it
            s = np.where(plate > thr, .5 + .9 * (fine > .3) + .9 * (plate > thr + .62), np.where(plate > thr - .22, 6.6 + .8 * k, s)); s = np.where(lace > 1.12 - .3 * k, np.maximum(s, 7.2), s)
            s = np.where(d > -34 + 15 * blob, 7.0 + 1.0 * fine, s); s = np.where(d > -14 + 9 * blob, 8.8 + .8 * fine, s)
            fr = 3.6 + 3.2 * np.sin(np.clip(face, 0, 1) * np.pi) + 1.5 * at(n['drip'], u, zz + f * 7); s = np.where(d > 9 + 8 * at(n['drip'], u, zz), fr, s); s = np.where((d > 16) & (d < 44) & (at(n['plate'], u * 1.4 + 40, zz + f * 5) > .75), .9, s)
            s = np.where(d > 38 + 9 * blob + 4 * fine, 7.8 + 1.2 * fine, s); end = 54 + 9 * blob + 6 * fine
        live = (d < end); a = np.clip(np.floor((u - 4 + 18 * blob) / 120 * 6) / 6, 0, 1)
        rgb = ramp[np.clip(np.round(s), 0, 9).astype(int)]; y1 = zz + 120; y0 = np.maximum(0, (y1 - np.maximum(0, h)).astype(int)); b = zz * BANDS // (Z1 - Z0)
        see = np.where(s < 2, .97, np.where(s < 6.6, .80, .88)) if lava else np.where(s < 6.4, .70, .86)      # (v73: melt and water let what is behind them through, crust and foam hardly do)
        for x in np.nonzero(live & (a > 0))[0]: col[y0[x]:y1 + 1, x] = rgb[x]; al[y0[x]:y1 + 1, x] = a[x] * see[x]; own[y0[x]:y1 + 1, x] = b
    # drops thrown off the crest and ahead of the foot: little clumps of two or three pixels, not single dots
    q = np.random.default_rng(11)
    for i in range(150 if lava else 170):
        zz = q.uniform(0, Z1 - Z0); p = (q.uniform() + f / N) % 1; x = CREST + 13 * np.interp(zz, np.arange(512), n['edge'][:, (f * 6) % TILE]) + q.uniform(-12, 30) + (30 + 26 * q.uniform()) * p; h = top * q.uniform(.55, 1) + (26 + 22 * q.uniform()) * p * 2 - 92 * p * p; y = int(zz + 120 - max(0, h)); x = int(x); r = 1 + (q.uniform() < .55) + (p < .4); b = int(zz) * BANDS // (Z1 - Z0)
        if h > 0 and 2 < x < W - 4 and 2 < y < H - 3: sl = (slice(y, y + r), slice(x, x + r)); col[sl] = ramp[9 if p < .4 else 7 if not lava else 6]; al[sl] = 1; own[sl] = b
    return col, al, own


def build(kind):
    n = dict(edge=noise(60, 26, 1), big=noise(44, 30, 2), fine=noise(5, 4, 3), lace=noise(15, 9, 4), streak=noise(48, 4, 5), blob=noise(11, 8, 6), drip=noise(12, 5, 7), plate=noise(17, 8, 8)); H = 322; S = Image.new('RGBA', (W * N, H * BANDS))
    for f in range(N):
        c, a, o = paint(kind, f, n)
        for b in range(BANDS): m = o == b; S.paste(Image.fromarray(np.dstack([np.where(m[..., None], c, 0), np.where(m, a * 255, 0)]).astype(np.uint8), 'RGBA'), (f * W, b * H))
    sheets.save('effects', kind, S, dict(w=W, h=H, ax=CREST + 30, ay=120 - Z0, res=1.5, rows=[['b%d' % b, N, 12, True] for b in range(BANDS)]))
    if kind == 'lavawave':
        import skins; sheets.save('effects', 'lavawave_g', skins.hue(S, 'g'), dict(w=W, h=H, ax=CREST + 30, ay=120 - Z0, res=1.5, rows=[['b%d' % b, N, 12, True] for b in range(BANDS)]))
    return S


if __name__ == '__main__':
    for k in sys.argv[1:] or ('tidewave', 'lavawave'): print(k, build(k).size)
