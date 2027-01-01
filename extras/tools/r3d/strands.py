"""The hair of the portraits: thin locks painted over the chunky shapes of the model, and loose ends that break its outline.
Only for the faces beside the health bar (fx3d.portraits). The strands run out from a crown above the head and fall with gravity; on fur they are short."""
import math
import numpy as np
HAIR = set('hair hair2 hair_ beard tache mane stub hairm'.split())
FUR = set('fur belly ear mane armf chest tip'.split())

def painter(b, fur):
    names = FUR | HAIR if fur else HAIR
    ids = [i for n, i in b.mats.i.items() if n in names]

    def paint(img, mat, grp, dep, fr, ink):
        H, W = mat.shape; solid = img[..., 3] > 0; hair = np.isin(mat, ids) & solid
        if not hair.any(): return
        cx, cy = fr(b.hl(-3, 24, 0))[:2]      # the crown, a little behind the top of the head
        Y, X = np.mgrid[:H, :W] + .5
        R = np.random.RandomState(7); base = img.copy()
        ys, xs = np.where(hair); order = R.permutation(len(ys))
        tone = np.zeros((H, W)); done = np.zeros((H, W), bool)

        def flow(x, y, curl):
            """the way a hair runs here: away from the crown, more and more downwards the further it has come"""
            dx, dy = x - cx, y - cy; d = math.hypot(dx, dy) + 1e-6; g = min(1., d / 30) if not fur else 0.
            vx, vy = dx / d * (1 - .6 * g), dy / d * (1 - .6 * g) + g; a = math.atan2(vy, vx) + curl; return math.cos(a), math.sin(a)

        def walk(x, y, n, curl):
            out = []
            for s in range(n):
                vx, vy = flow(x, y, curl * math.sin(s * .8)); x += vx; y += vy; out.append((int(x), int(y)))
            return out

        # ---- the locks: a light strand with a dark one beside it
        for k in order:
            y, x = ys[k], xs[k]
            if done[y, x]: continue
            n = R.randint(3, 6) if fur else R.randint(6, 13); v = (.07, .12, -.09, -.05)[R.randint(4)]
            for i, j in walk(x + .5, y + .5, n, R.uniform(-.35, .35)):
                if not (0 <= i < W and 0 <= j < H and hair[j, i]): break
                if not done[j, i]:
                    tone[j, i] = v; done[j, i] = True
                    side = i + 1
                    if side < W and hair[j, side] and not done[j, side]: tone[j, side] = -.07 if v > 0 else .04; done[j, side] = True
        c = base[..., :3].astype(float); t = tone[..., None]
        lit = c + (np.array((255., 240, 214)) - c) * np.clip(t * .75, 0, 1); dark = c * np.clip(1 + t * 1.25, 0, 1)
        img[..., :3] = np.where((hair & (tone > 0))[..., None], lit, np.where((hair & (tone < 0))[..., None], dark, c))

        # ---- loose ends: single hairs that leave the outline, so that it is no row of blocks and points
        empty = ~solid; edge = hair & (np.roll(empty, 1, 0) | np.roll(empty, -1, 0) | np.roll(empty, 1, 1) | np.roll(empty, -1, 1))
        ys, xs = np.where(edge); last = []
        for k in R.permutation(len(ys)):
            y, x = int(ys[k]), int(xs[k])
            if any(abs(x - i) + abs(y - j) < 5 for i, j in last): continue
            last.append((x, y)); n = R.randint(1, 3) if fur else R.randint(2, 4); bend = R.choice((-1, 1)) * R.uniform(.35, .9)
            col = img[y, x].copy()
            for i, j in walk(x + .5, y + .5, n, bend):
                if 0 <= i < W and 0 <= j < H and not solid[j, i]: img[j, i] = col; mat[j, i] = mat[y, x]
    return paint
