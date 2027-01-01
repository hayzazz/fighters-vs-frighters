"""Run from the project root with Python, NumPy and imageio-ffmpeg (or ffmpeg on the path)."""
import base64
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import numpy as np

R = 48000
rng = np.random.default_rng(120)
pi = np.pi
sin, exp = np.sin, np.exp
out = Path('sounds')
out.mkdir(exist_ok=True)


def ffmpeg():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        return shutil.which('ffmpeg')


def decode(data):
    """The compressed file as the game gets it: an array of (samples, channels) and the rate."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / 'audio.mp3'
        path.write_bytes(data)
        head = subprocess.run([ffmpeg(), '-hide_banner', '-i', str(path)], capture_output=True).stderr.decode()
        channels = 2 if 'stereo' in head else 1
        rate = int(head.split(' Hz')[0].split()[-1])
        raw = subprocess.run([ffmpeg(), '-v', 'error', '-i', str(path), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, '<f4').reshape(-1, channels).astype(float), rate


def codec(x, music):
    """Variable bit rate MP3, the best setting for effects and the second best for music. Read back for QC."""
    x = x if x.ndim == 2 else x[:, None]
    args = ['-f', 'f32le', '-ar', str(R), '-ac', str(x.shape[1]), '-i', '-', '-c:a', 'libmp3lame', '-q:a', '2' if music else '0']
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / 'audio.mp3'
        subprocess.run([ffmpeg(), '-v', 'error', *args, '-map_metadata', '-1', '-id3v2_version', '0', str(path)],
                       input=x.astype('<f4').tobytes(), check=True)
        data = path.read_bytes()
    y, rate = decode(data)
    assert rate == R and len(y) >= len(x)
    y = y[:len(x)]
    return base64.b64encode(data).decode(), y if y.shape[1] == 2 else y[:, 0]


def times(d):
    return np.arange(round(R*d))/R


def rms(x):
    return np.sqrt(np.mean(x*x))


def band(t, freq, width):
    """Noise around one frequency. Above 400 Hz it also has a faint, falling tail of air, like real wind and breath."""
    f = np.fft.rfftfreq(len(t), 1/R)
    shape = exp(-.5*((f-freq)/width)**2)
    if freq >= 400:
        shape = np.hypot(shape, .05*(freq/np.maximum(f, freq))*(f > freq)*np.clip((20000-f)/3000, 0, 1))
    b = np.fft.irfft(np.fft.rfft(rng.normal(size=len(t))) * shape * np.minimum(f/75, 1), len(t))
    return b/rms(b)


def pan(x, side):
    """One channel to two: -1 left, 0 middle, 1 right, always equally loud."""
    a = (side+1)*pi/4
    return x[:, None]*np.sqrt(2)*np.array([np.cos(a), sin(a)])


def room(x, length, wet, loop=False):
    """Music (two channels) gets a different echo on each side, which is what makes a room sound wide."""
    if x.ndim == 2:
        return np.stack([room(x[:, 0], length, wet, loop), room(x[:, 1], length, wet, loop)], 1)
    t = times(length)
    ir = (band(t, 850, 1500) + .25*band(t, 3400, 2300))*exp(-6*t/length) + .09*band(t, 8000, 3200)*exp(-13*t/length)
    ir[t < .019] = 0
    ir /= np.linalg.norm(ir)
    for delay, gain in [(.026, .5), (.041, -.32), (.067, .37)]:
        ir[int(delay*R)] += gain
    n = len(x) if loop else len(x)+len(t)
    return x + wet*np.fft.irfft(np.fft.rfft(x, n)*np.fft.rfft(ir, n), n)[:len(x)]


def limit(x, peak):
    """Turns the volume down for an instant around a peak. The wave keeps its shape: nothing is cut off."""
    level = abs(x) if x.ndim == 1 else abs(x).max(1)
    g = np.minimum(1, peak/np.maximum(level, 1e-9))
    n = round(.0015*R)
    k = 1                      # the lowest gain within 1.5 ms on either side
    low = np.pad(g, n, constant_values=1)
    while k < 2*n+1:
        s = min(k, 2*n+1-k)
        low = np.minimum(low[:-s], low[s:])
        k += s
    w = np.hanning(2*n+1)
    w /= w.sum()
    m = len(low)+2*n
    smooth = np.fft.irfft(np.fft.rfft(np.pad(low, n, mode='edge'), m+2*n)*np.fft.rfft(w, m+2*n), m+2*n)[2*n:2*n+len(low)]
    smooth = np.clip(smooth, 0, 1)
    return x*(smooth if x.ndim == 1 else smooth[:, None])


def master(x, target, peak):
    x = x*target/rms(x)
    loud = rms(peak*np.tanh(x/peak))      # as loud as the first mix, which clipped its peaks
    for _ in range(4):
        y = limit(x, peak)
        x = x*min(loud/rms(y), 1.25)
    return limit(x, peak)


def check(name, y, music=False):
    peak = np.max(abs(y))
    start = np.argmax((abs(y) if y.ndim == 1 else abs(y).max(1)) > .001)*1000/R
    step = np.max(abs(y[0]-y[-1]))
    print(f'{name:15} {20*np.log10(rms(y)):6.2f} RMS {20*np.log10(peak):6.2f} peak dBFS  '
          f'{start:.2f} ms   join {step:.6f}')
    assert .01 < peak < .95 and (start < 5 or music)
    if music:
        assert step < np.percentile(abs(np.diff(y, axis=0)), 99.9)


def hz(note):
    return 440*2**((note-69)/12)


def bell(t, f):
    return sum(a*sin(2*pi*f*k*t)*exp(-d*t) for k, a, d in
               [(1, 1, 1.5), (1.003, .46, 2), (.5, .25, 1.25), (1.195, .12, 3),
                (2.02, .28, 4), (2.76, .22, 5), (4.16, .12, 9), (6.2, .06, 22)])


def score(boss):
    beat = .64 if boss else .8
    x = np.zeros((len(times(96*beat)), 2))

    def add(pos, sound, gain, side=0):
        i = round(pos*beat*R)
        n = min(len(x)-i, len(sound))
        sound = sound*gain if sound.ndim == 2 else pan(sound*gain, side)
        sound[-400:] *= np.linspace(1, 0, 400)[:, None]
        x[i:i+n] += sound[:n]
        x[:len(sound)-n] += sound[n:]

    # Four-beat bars. A descending reply changes the cadence on each return.
    chords = [(38, 53, 57), (34, 50, 57), (43, 58, 62), (33, 52, 61),
              (38, 53, 60), (41, 57, 60), (40, 55, 58), (33, 55, 61)]
    tune = [(74, 69, 77, 76), (74, 65, 69), (70, 74, 81, 79), (76, 73),
            (69, 65, 74, 72), (69, 72, 77), (76, 70, 67, 74), (73, 69)]
    for bar in range(24):
        pos = bar*4
        root, third, top = chords[bar % 8]
        t = times(beat*5)
        for note in [root, third, top]:
            f = hz(note)
            phase = 2*pi*f*t + .055*sin(t*30)
            strings = sum(pan(sum(sin(phase*h + drift*t*h)/h**1.45 for h in range(1, 13)), side)
                          for drift, side in [(-2.1, -.7), (.7, 0), (1.4, .7)])
            add(pos, strings*(sin(pi*t/(beat*5))**2)[:, None], .096 if note == root else .048)
        notes = tune[bar % 8]
        if bar == 15:
            notes = (73, 76, 79, 81)
        if bar == 23:
            notes = (76, 73, 69, 61)
        for j, note in enumerate(notes):
            offset = [0, 1.5, 2, 3.5][j]
            if bar in (8, 9, 12, 13) and j == 1:
                continue
            t = times(3.5)
            stroke = bell(t, hz(note))*(1-exp(-450*t))
            add(pos+offset, stroke, [.48, .24, .37, .26][j], [-.1, .2, .05, -.2][j])
            if bar >= 16 or boss:
                add(pos+offset+.015, bell(t, hz(note-12))*exp(-3*t), .21)
        if bar % 8 == 0:
            add(pos, bell(times(6), hz(50)), .52)
        for j in range(8):
            if not boss and j not in (0, 3, 6):
                continue
            t = times(.62)
            f = hz([root, root+12, top, root+7, root, third, top, third][j])
            pluck = sum(sin(2*pi*f*k*(1+.00023*k*k)*t)*exp(-(7+k*2)*t)/k
                        for k in range(1, 17) if f*k < 18000)
            add(pos+j*.5, pluck, .6 if boss else .35, .35 if j % 2 else -.35)
        for j in ([0, 1, 2, 3] if boss else [0, 2]):
            t = times(.5)
            for d, gain in [(0, .82), (.31, .39)]:
                drum = sin(2*pi*((54+11*d)*t+2.8*(1-exp(-33*t)))) + .24*band(t, 115, 70)
                add(pos+j+d, drum*exp(-15*t)*(1-exp(-700*t)), gain)
            if boss:
                t = times(.32)
                add(pos+j+.5, band(t, 5500, 1900)*exp(-38*t), .095, .3)
                if j % 2:
                    add(pos+j, (band(t, 1500, 1250)+1.7*sin(1080*t))*exp(-20*t), .35)
                if bar % 4 == 3 and j == 3:
                    for k in range(1, 4):
                        add(pos+j+k*.25, sin((990-130*k)*t)*exp(-16*t), .56, .3*(k-2))
    t = times(beat*96)
    x += np.stack([.037*band(t, 370, 130)*(1+sin(2*pi*t/(beat*16))) for _ in range(2)], 1)
    x = master(room(x, 2.9, .32, True), .078 if boss else .071, .48)
    # Include the music on both sides of the edit so codec padding is never heard.
    pad = R//2
    audio, y = codec(np.pad(x, ((pad, pad), (0, 0)), mode='wrap'), True)
    name = 'grave-boss' if boss else 'grave'
    check(name, y[pad:-pad], True)
    return name, dict(audio=audio, start=.5, duration=len(x)/R)


def save(name, bank):
    (out / (name+'.js')).write_text('document.currentScript.bank='+json.dumps(bank)+';\n')


def throat(t, name, variation):
    # A glottal pulse train excites moving mouth resonances. Alternate pulses
    # weaken and split into subharmonics for the undead.
    john = name == 'cryJohn'
    pitch = {'cryJohn': [142, 212, 178, 112], 'groan': [77, 101, 71, 51],
             'sayHulk': [57, 104, 96, 46], 'roar': [65, 90, 58, 42]}[name]
    u = t/t[-1]
    f = np.interp(u, [0, .22, .72, 1], pitch)*variation
    f *= 1 + (.018 if john else .062)*band(t, 24, 20) + .018*sin(t*33)
    phase = 2*pi*np.cumsum(f)/R
    a = np.interp(u, [0, .22, .7, 1], [340, 810, 710, 430] if john else [250, 470, 660, 290])
    b = np.interp(u, [0, .35, .8, 1], [1670, 1280, 1210, 850] if john else [740, 890, 1160, 740])
    x = .36*sin(phase)
    for k in range(2, 36):
        freq = k*f
        amp = exp(-((freq-a)/135)**2) + .6*exp(-((freq-b)/155)**2) + .23*exp(-((freq-2490)/280)**2)
        x += sin(k*phase)*amp/k**.35
    if not john:
        x = x*(.7+.32*sin(phase/2)+.2*band(t, 32, 12)) + .26*sin(phase/2)
    breath = band(t, 1050, 650)*(.08 if john else .19)
    return np.tanh(1.5*x+breath)*np.interp(u, [0, .14, .52, .85, 1], [.04, 1, .84, .51, 0])


# Centre frequency, duration and strength of steel resonance.
swings = {'slash': (930, .27, .17), 'slashBig': (560, .4, .22),
          'flurry': (1550, .14, .13), 'thrust': (1120, .28, .11),
          'swordThrow': (720, .43, .28), 'swordSpin': (820, .204, .08),
          'heft': (245, .31, 0), 'fist': (410, .21, 0), 'giant': (170, .53, 0),
          'axeBig': (348, .41, .12), 'lob': (310, .32, 0), 'jump': (690, .21, 0), 'leap': (490, .34, 0),
          'falling': (1800, 1.12, 0), 'grabReach': (550, .17, 0), 'throwBody': (275, .4, 0)}
# Drum fundamental, decay in seconds, crack frequency and metallic partial.
hits = {'cut': (98, .21, 2500, 1880), 'onFlesh': (86, .14, 540, 0),
        'heavyHit': (65, .32, 670, 0), 'thunk': (141, .18, 1290, 0),
        'swordCatch': (156, .31, 1300, 1250), 'fall': (92, .27, 720, 0),
        'guard': (142, .42, 3400, 810), 'guardSoft': (116, .17, 760, 0),
        'crit': (98, .36, 3100, 1700), 'hurt': (115, .23, 410, 0),
        'blunt': (101, .19, 940, 0), 'bluntBig': (68, .33, 800, 0),
        'bones': (340, .24, 2110, 0), 'empty': (530, .085, 3500, 0),
        'thump': (108, .21, 850, 0), 'grab': (203, .16, 1400, 0),
        'boss': (73, 1.15, 580, 347), 'hit': (128, .18, 1450, 0), 'grabHold': (155, .15, 1190, 0),
        'die': (92, .39, 750, 0), 'rockHit': (153, .23, 1950, 0),
        'slam': (58, .69, 990, 0), 'boom': (53, .83, 1320, 0),
        'bossdie': (61, 1.45, 1850, 0), 'quake': (55, 1.6, 399, 0)}
voices = dict(cryJohn=.74, groan=.9, sayHulk=1.86, roar=1.24)


def take(name, variant):
    v = [1, .915, 1.078][variant]
    if name in voices:
        t = times(voices[name]/v)
        x = throat(t, name, v)
    elif name in swings:
        f, d, steel = swings[name]
        t = times(d/v)
        u = t/t[-1]
        f *= v
        if name in ('falling', 'thrust'):
            u = 1-u
        x = sum(band(t, f*k, f*k*.56)*exp(-((u-pos)/.2)**2)*level
                for k, pos, level in [(1, .18, 1), (2, .34, .59), (4, .47, .26)])
        x += .55*band(t, 190, 110)*exp(-((u-.26)/.25)**2)
        x += steel*bell(t, f*2.2)*sin(pi*u)**2
        if name == 'swordSpin':
            x *= .73+.27*sin(4*pi*u)
        if name in ('jump', 'swordThrow', 'lob', 'falling'):
            x += .28*sin(2*pi*(150*t+370*t*u))*sin(pi*u)
        x += .16*band(t, f, f*.4)*exp(-t*44)
    elif name in hits:
        f, d, crack, steel = hits[name]
        t = times(d)
        f *= v
        x = sin(2*pi*(f*t+2.2*(1-exp(-80*t))))*exp(-6*t/d)
        x += band(t, crack*v, crack*.61)*exp(-42*t)*.54
        x += band(t, 210, 145)*exp(-7*t/d)*.56
        if steel:
            x += .24*bell(t, steel*v)*exp(-9*t)
        if name in ('swordCatch', 'rockHit', 'bones', 'fall', 'die', 'thunk'):
            x += .45*band(t, 740*v, 240)*exp(-abs(t-.043)*93)
        if d > .6:
            x += band(t, 95, 55)*exp(-3.9*t/d)
            for a in rng.uniform(.02, d*.7, 14):
                x += .26*band(t, rng.uniform(500, 2400), 530)*exp(-100*abs(t-a)-3*a/d)
    elif name == 'crossbow':
        t = times(.39)
        x = band(t, 2700, 1700)*exp(-105*t) + .6*band(t, 550, 340)*exp(-31*t)
        # Dispersive bowstring and a second click as the catch returns.
        for k in range(1, 16):
            x += sin(2*pi*186*v*k*(1+.00035*k*k)*(t+.004*(1-exp(-140*t))))*exp(-(13+3*k)*t)/k
        x += .32*band(t, 1850, 400)*exp(-155*abs(t-.064))
    else:
        t = times(1.18 if name == 'special' else .81)
        x = .21*band(t, 2800, 1650)*exp(-9*t)
        notes = {'summon': [43, 50, 58, 62], 'special': [62, 69, 74, 77, 81],
                 'unsheathe': [86, 93]}[name]
        for k, note in enumerate(notes):
            u = np.maximum(0, t-k*(.092 if name == 'special' else .03))
            x += bell(u, hz(note)*v)*exp(-3*u)*.44
        if name == 'unsheathe':
            x += band(t, 3400, 1300)*exp(-((t-.12)/.09)**2)*.43
    x *= np.minimum(t/.0008, 1)*np.minimum((t[-1]-t)/.03, 1)
    x = room(x, .32, .23 if name in voices else .12)
    x *= np.minimum((t[-1]-t)/.035, 1)
    soft = name in ('onFlesh', 'heavyHit', 'heft', 'swordSpin', 'flurry')
    x = master(x, .125 if soft else .195, .62 if soft else .82)
    audio, y = codec(x, False)
    check(name+str(variant), y)
    return audio


if __name__ == '__main__':
    for boss in [False, True]:
        save(*score(boss))
    bank = {}
    for name in [*swings, *hits, *voices, 'crossbow', 'special', 'unsheathe', 'summon']:
        count = 3 if name in ('slash', 'slashBig', 'cut', 'onFlesh', 'groan', 'fist', 'crossbow', 'swordSpin') else 2
        bank[name] = [take(name, i) for i in range(count)]
    save('effects', bank)
