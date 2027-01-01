"""Renders every music loop and effect into sounds/, four at a time (about seven minutes).
Run from the project root: python tools/sounds.py      (needs NumPy, imageio-ffmpeg and Node.js)
"""
from concurrent.futures import ProcessPoolExecutor
import os
import sys
import numpy as np
import grave_audio as g


def work(job):
    kind, *a = job
    if kind == 'grave':
        g.rng = np.random.default_rng(120+a[0])
        g.save(*g.score(a[0]))
    elif kind == 'stage':
        import stage_music as m
        g.rng = np.random.default_rng(121+2*list(m.parts).index(a[0])+a[1])
        m.render(*a)
    elif kind == 'base':
        g.rng = np.random.default_rng([120, *a[0].encode()])
        return a[0], [g.take(a[0], i) for i in range(a[1])]
    else:
        import sound_effects as s
        name, index, count = a
        g.rng = np.random.default_rng(1200+index)
        return name, [s.render(name, s.cues[name][i], i) for i in range(count)]


def main():
    import review_audio
    import sound_effects as s
    import stage_music as m
    three = ('slash', 'slashBig', 'cut', 'onFlesh', 'groan', 'fist', 'crossbow', 'swordSpin')
    base = [*g.swings, *g.hits, *g.voices, 'crossbow', 'special', 'unsheathe', 'summon']
    music = [('grave', False), ('grave', True)] + [('stage', n, b) for n in m.parts for b in ([False] if n in ('menu', 'tutorial') else [False, True])]
    first = [('base', n, 3 if n in three else 2) for n in base]
    rest = [('more', n, i, 3 if n in s.frequent else 2) for i, n in enumerate(s.cues) if n not in base]
    with ProcessPoolExecutor(4) as pool:
        loops = [pool.submit(work, j) for j in music]
        effects, ensemble = (dict(pool.map(work, jobs, chunksize=4)) for jobs in (first, rest))
        for f in loops:
            f.result()
    g.save('effects', effects)
    g.save('ensemble', ensemble)
    review_audio.rebuild()


if __name__ == '__main__':
    for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
        os.environ.setdefault(k, '1')
    sys.exit(main())
