"""Decode and measure the shipped banks with ffmpeg, independently of rendering.
Run from the repository root with python tests/audio_levels.py.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import base64
import json
import sys
import numpy as np
sys.path.insert(0, 'tools')
import grave_audio as g


def decode(encoded, channels):
    y, rate = g.decode(base64.b64decode(encoded, validate=True))
    assert rate == 48000 and y.shape[1] == channels
    return y


def levels(y):
    assert np.isfinite(y).all()
    return 20*np.log10([np.max(abs(y)), np.sqrt(np.mean(y*y))])


def check():
    files = list(Path('sounds').glob('*.js'))
    size = sum(p.stat().st_size for p in files)
    assert size < 75_000_000
    stats, tracks, samples = [], [], {}
    with ThreadPoolExecutor(8) as pool:
        for path in sorted(files):
            data = json.loads(path.read_text().split('bank=')[1].strip()[:-1])
            if 'audio' in data:
                y = decode(data['audio'], 2)
                a, b = [round(s*48000) for s in (data['start'], data['start']+data['duration'])]
                assert 60 <= data['duration'] <= 120 and 1920 <= a < b <= len(y)
                # Identical to the runtime blend at the source sample rate.
                y[b-1920:b] += (y[a-1920:a]-y[b-1920:b])*(np.arange(1920)/1920)[:, None]
                loop = y[a:b]
                join = np.max(abs(loop[-1]-loop[0]))
                assert join < np.percentile(abs(np.diff(loop, axis=0)), 99.9), path
                peak, rms = levels(loop)
                assert peak < -3 and -25 < rms < -21
                tracks.append((peak, rms, join, data['duration']))
                if path.stem == 'heaven-boss':
                    backing = loop[:96000].mean(1)
                continue
            for name, takes in data.items():
                assert 2 <= len(takes) <= 3 and len(set(takes)) == len(takes), name
                for y in pool.map(lambda take: decode(take, 1)[:, 0], takes):
                    peak, rms = levels(y)
                    onset = np.flatnonzero(abs(y) >= .001)[0]/48
                    assert peak < 0 and -25 < rms < -12 and onset < 5, name
                    stats.append((peak, rms, onset))
                    samples[name] = y
    # Conservative overload. Skip the compressor and the duplicate/voice gates.
    for name in 'slash cut heavyHit quake onBone onMetal groan hit hammerHit thunder die onFlesh joltHit chop bossdie bluntBig rifle fist crack pock'.split():
        y = samples[name][:len(backing)]
        backing[:len(y)] += y
    x = np.clip(backing*.8*.55*(1/.7)**1.25, -1, 1)
    limited = np.where(abs(x) < .75, x, np.sign(x)*(.75+.19*np.tanh((abs(x)-.75)/.19)))
    assert np.max(abs(limited)) < .95
    print(size, 'bytes,', len(samples), 'effects,',len(stats),'takes,',len(tracks),'loops')
    print('Take peak, RMS (dBFS), onset (ms), min/max', np.min(stats, axis=0), np.max(stats, axis=0))
    print('Loop peak, RMS, join, seconds, min/max', np.min(tracks, axis=0), np.max(tracks, axis=0))
    print('Simulated 20-layer peak dBFS', levels(limited)[0])


if __name__ == '__main__':
    check()
