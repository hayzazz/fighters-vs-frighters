"""Decode and measure the shipped banks with bpy/aud, independently of rendering.
Run from the repository root with python extras/tests/audio_levels.py.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import base64
import json
import numpy as np
import bpy  # registers aud
import aud


def decode(folder, encoded, music=False):
    raw = base64.b64decode(encoded, validate=True)
    file = folder / ('take.wav' if raw.startswith(b'RIFF') else 'take.flac' if raw.startswith(b'fLaC') else 'take.mp3')
    file.write_bytes(raw)
    sound = aud.Sound(str(file)).cache()
    rate, channels = sound.specs
    if music:
        assert channels == 2 and rate == 48000
        return sound.data().astype(float)
    assert channels == 1 and rate == 24000
    return sound.data().flatten().astype(float)


def levels(y):
    assert np.isfinite(y).all()
    return 20*np.log10([np.max(abs(y)), np.sqrt(np.mean(y*y))])


def check():
    files = list(Path('sounds').glob('*.js'))
    size = sum(p.stat().st_size for p in files)
    assert size < 115_000_000  # PCM effects and 192 kb/s stereo score
    stats, tracks, samples = [], [], {}
    with TemporaryDirectory() as temp:
        for path in sorted(files):
            data = json.loads(path.read_text().split('bank=')[1].strip()[:-1])
            if 'audio' in data:
                stereo = decode(Path(temp), data['audio'], music=True)
                a, b = [round(s*48000) for s in (data['start'], data['start']+data['duration'])]
                assert 60 <= data['duration'] <= 120 and 1920 <= a < b <= len(stereo)
                stereo[b-1920:b] += (stereo[a-1920:a]-stereo[b-1920:b])*np.arange(1920)[:,None]/1920
                loop = stereo[a:b]
                assert .5 < np.corrcoef(loop.T)[0,1] < .995, path
                for channel in loop.T:
                    join = abs(channel[-1]-channel[0])
                    assert join < np.percentile(abs(np.diff(channel)), 99.9), path
                    peak, rms = levels(channel)
                    assert peak < -3 and -25 < rms < -21, path
                tracks.append((peak, rms, join, data['duration']))
                if path.stem == 'heaven-boss':
                    backing = loop[:96000:2,0].copy()
                continue
            for name, takes in data.items():
                assert (len(takes) == 1 if name in ['sayBaron', 'sayWitch', 'packHowl', 'alphaHowl', 'howl', 'wolfhowl'] else 2 <= len(takes) <= 3) and len(set(takes)) == len(takes), name
                for take in takes:
                    assert base64.b64decode(take)[:4] == b"RIFF", name
                    y = decode(Path(temp), take)
                    peak, rms = levels(y)
                    onset = np.flatnonzero(abs(y) >= .001)[0]/24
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
