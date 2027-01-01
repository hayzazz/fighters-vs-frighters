"""Original stage scores. Run from the project root after grave_audio.py."""
import sys
import numpy as np
import grave_audio as g
from grave_audio import R, sin, exp, pi, hz, band, bell, times

# Tonic, seconds per beat, bars, solo, scale, bass degrees, melody in eighths.
# Digits are scale steps above the tonic, dots sustain and a dash rests.
parts = {
    'menu': (38, .72, 32, 'comb', 'minor', '05203440',
             '2.47.6 4..2.1 3.58.7 4...2. 5.43.2 1.35.3 41.26. 0.....'),
    'desert': (40, .755, 24, 'reed', 'east', '01034014',
               '0.124.32 1..0.1.. 4.56.421 3..21.0. 6.54.2.1 0..24.5. 32.10.12 4...1...'),
    'forest': (38, .76, 24, 'lute', 'dorian', '03640314',
               '0..4.23. 5.3..4.. 6..31..0 4...21.. 0..24.7. 5.43.2.. 13.2.01. 4...-..1'),
    'cavern': (36, 1.14, 16, 'drop', 'dark', '01030541',
               '4...-..1 -..3.... 0....-.. -..6..5. 4....1.. -..3..2. 1...-... -.....1.'),
    'lab': (37, .58, 32, 'coil', 'dark', '03014013',
            '0.30.41. 36.3.1.0 0.40.61. 51.31... 4.74.31. 04.0.3.4 1.51.73. 61.3.10.'),
    'harvest': (43, .79, 24, 'comb', 'phrygian', '01514031',
                '4.1.0..1 3.1..04. 5.42.1.. 0..1..3. 4.6.7..8 7.4..12. 3.20.1.. 4..1.0..'),
    'village': (38, .93, 20, 'koto', 'in', '01030401',
                '4...1.0. -..14... 5.7...4. 31..0... 4.5..74. -..51... 0...4.31 1..0....'),
    'harbour': (38, .68, 32, 'free', 'minor', '05160431',
                '0...-14. 3..1..-. 1...56.. 4..1-0.. 7...-81. 6..3.1.. 3.41..-. 1...0...'),
    'inferno': (34, .46, 40, 'brass', 'phrygian', '06140314',
                '0.001.43 6.36.10. 1.115.43 41.04... 0.004.76 3.53.41. 15.31.01 4.41.10.'),
    'heaven': (33, .62, 32, 'choir', 'harmonic', '05341054',
               '7...6.4. 5..432.. 3.5.8.7. 6...41.. 1..3.5.8 7.4.2... 5..3.2.1 6...4...'),
    'road': (42, .98, 20, 'lute', 'minor', '00503450',
             '0...2..4 -...1... 5..42... 0...-... 3...52.. 4..1..2. 0...5..3 2..10...'),
    'swamp': (40, .8, 24, 'bubble', 'dark', '03013051',
              '0..3.41. 6.3..10. -..04..5 1.2..1.. 3..6.75. 4.01.3.. 5..31..0 1..0.-..'),
    'castle': (38, .81, 24, 'organ', 'harmonic', '05346014',
               '4.62.4.7 5.20.1.2 3..57.8. 6.41.2.. 6.81.3.6 7.42.0.. 13.5.3.1 4..6.4..'),
    'carnival': (45, .52, 48, 'steam', 'harmonic', '04103540',
                 '0247.4 6.46.4 1358.5 7.42.. 3578.7 5.20.2 6468.6 7..420'),
    'tutorial': (43, .59, 32, 'marimba', 'major', '03140340',
                 '024.5.42 3.5.7... 1.3.5.31 4..21... 024.7.98 7.5.3... 41.23.1. 0...-.12'),
}
scales = dict(minor=[0,2,3,5,7,8,10], harmonic=[0,2,3,5,7,8,11],
              phrygian=[0,1,3,5,7,8,10], dark=[0,1,3,6,7,9,10],
              east=[0,1,4,5,7,8,10], dorian=[0,2,3,5,7,9,10],
              major=[0,2,4,5,7,9,11])
scales['in'] = [0,1,3,5,7,8,10]


def instrument(kind, f, length):
    t = times(length)
    p = 2*pi*f*t
    breath = band(t, 1300, 750)
    attack = .006
    if kind in ('lute', 'koto', 'bass', 'marimba'):
        bend = .009 if kind == 'koto' else .002
        p += 2*pi*f*bend*(1-exp(-17*t))
        x = sum(sin(p*k*(1+.00015*k*k))*exp(-(4+.88*k)*t)/k for k in range(1, 19) if f*k < 16000)
        if kind == 'marimba':
            x = sin(p)*exp(-7*t)+.38*sin(3.98*p)*exp(-25*t)
        x += .19*breath*exp(-88*t)
        if kind == 'koto':
            x += .4*sin(p*2.004)*exp(-5*t)
    elif kind == 'comb':
        x = .63*bell(t, f)+.12*breath*exp(-125*t)+.14*sin(p*5.33)*exp(-12*t)
    elif kind in ('drop','bubble','coil'):
        x = sin(p*(1-.32*exp(-32*t))+.6*sin(2*p)*exp(-8*t))*exp(-6*t)
        x += .35*sin(2.01*p)*exp(-11*t)+.1*breath*exp(-55*t)
        if kind == 'coil':
            x += .42*sin(p+3*sin(3.01*p)*exp(-16*t))*exp(-10*t)
        if kind == 'bubble':
            x += .5*sin(.5*p*(1-.28*exp(-26*t)))*exp(-9*t)
    elif kind in ('choir','strings','brass'):
        attack = .12 if kind != 'brass' else .025
        p += .08*sin(31*t)
        x = 0
        for k in range(1, 21):
            if f*k > 16000:
                break
            formant = exp(-((f*k-690)/220)**2)+.55*exp(-((f*k-1210)/180)**2)
            amp = (.25/k+.47*formant) if kind == 'choir' else k**(-1.23)
            # three players: one in the middle, one on either side
            x = x + amp*.34*(g.pan(sin(p*k), 0)+g.pan(sin((p*1.004+.4)*k), .75)+g.pan(sin((p*.997-.3)*k), -.75))
        if kind == 'brass':
            x = np.tanh(2*x)*exp(-2*t)[:, None]
    else:
        attack = .033
        p += .08*sin(32*t)
        if kind == 'steam':
            p += .13*sin(14*t)
            x = .6*sin(p)+.28*sin(2*p)+.31*sin(1.009*p)+.13*sin(4*p)+.09*breath
        elif kind == 'organ':
            x = .61*sin(p)+.31*sin(2*p)+.23*sin(3*p)+.2*sin(.5*p)+.1*sin(6*p)
        else:
            x = sum(sin(p*k)/k**1.26 for k in range(1, 20, 2) if f*k < 16000)
            if kind == 'free':
                x = .6*x+.42*sin(p*1.006)+.31*sin(2*p)
            x += .05*breath
    shape = (1-exp(-t/attack))*np.minimum(1, (length-t)/min(.13, length*.28))
    return x*(shape if x.ndim == 1 else shape[:, None])


def render(name, boss):
    root, beat, bars, kind, scale, progression, tune = parts[name]
    beat *= .83 if boss else 1
    lines = tune.split()
    steps = len(lines[0])
    assert all(len(line) == steps for line in lines)
    beats = steps//2
    duration = bars*beats*beat
    assert 60 <= duration <= 120, (name,duration)
    x = np.zeros((round(duration*R), 2))
    sparse = name in ('road','cavern','village')
    notes = scales[scale]
    cache = {}

    def freq(degree):
        return hz(root+degree//7*12+notes[degree%7])

    def mix(pos, a, level, side=0):
        if a.ndim == 1:
            a = g.pan(a, side)
        i = round(pos*beat*R) % len(x)
        n = min(len(x)-i, len(a))
        x[i:i+n] += a[:n]*level
        x[:len(a)-n] += a[n:]*level

    def play(pos, sound, degree, length, gain, side=0):
        key = (sound, degree, round(length, 3))
        if key not in cache:
            cache[key] = instrument(sound, freq(degree), length)
        mix(pos, cache[key], gain, side)

    def drum(pos, f, strength, decay=.35, snap=.16, side=None):
        side = (0 if f < 90 else .25 if f < 130 else -.25) if side is None else side
        t = times(decay)
        skin = sin(2*pi*(f*t+1.45*(1-exp(-65*t))))+.33*sin(2*pi*f*1.52*t)
        noise = band(t, 1200, 1100)*snap + .18*band(t, f*2, f)
        mix(pos, (skin+noise)*exp(-6*t/decay)*(1-exp(-850*t)), strength, side)

    for bar in range(bars):
        pos, turn, i = bar*beats, bar//8, bar%8
        if bars == 20 and bar >= 16: i += 4
        base = int(progression[i])
        line = lines[i]
        if name == 'harbour':
            # Swelling surf and a bending, dissonant answer below the waterline.
            t = times(beat*7)
            swell = sin(pi*t/t[-1])**3
            mix(pos, swell*(band(t,230,160)+.18*band(t,1700,920)), .106)
            if bar%2 == 0:
                phase = 2*pi*freq(0)*(t+.032*sin(1.8*t))
                mix(pos, swell*(sin(phase)+.48*sin(phase*1.506)+.21*sin(phase*2.11)), .34)
                mix(pos+2, g.bell(t,freq(15 if i==2 else 11))*swell, .39)
        if name == 'carnival':
            # Alternating bass and wheezing off-beat reeds.
            play(pos,'brass',base-7,beat*.74,.52)
            for off in (1,2):
                for k in (2,4,7):
                    play(pos+off,'steam',base+k,beat*.32,.19,.4*(off*2-3))
        # The middle passage answers in a lower register before the final reprise.
        bridge = turn == 1 and bars >= 24
        full = boss or bar >= bars-8
        solo = 14 if kind not in ('choir','brass','free','bubble') else 7
        if bridge and solo == 14:
            solo -= 7
        for j, n in enumerate(line):
            if not n.isdigit():
                continue
            count = 1
            while j+count < steps and line[j+count] == '.':
                count += 1
            at = pos+j/2
            if name in ('harvest','swamp','harbour') and j%2:
                at += .105
            note = int(n)+solo
            if bridge and i in (2,3,6):
                note += 2
            length = count*beat*.47
            if kind in ('comb','drop','bubble','koto'):
                length += 1.18
            play(at, kind, note, length, .5 if kind != 'choir' else .8)
            if name == 'harbour':
                play(at+1.55,kind,note, length,.21,-.5)
                play(at+3.1,kind,note-7,length,.13,.5)
            if name == 'carnival':
                t = times(length)
                f = freq(note)
                mix(at,g.bell(t,f)*np.minimum(1,(length-t)*40),.21)
                mix(at,sin(2*pi*f*1.009*t+.09*sin(36*t))*sin(pi*t/length)**2,.14)
            if name in ('cavern','village','swamp'):
                play(at+.75, kind, note, length, .16, -.6)
                play(at+1.5, kind, note, length, .063, .6)
            if full and j == 0 and not sparse:
                play(at+.014, 'strings' if name != 'heaven' else 'organ', note-7, beat*1.55, .23)
            if name == 'heaven' and j % 2 == 0:
                play(at, 'choir', note+2, length+.22, .35)
            if name == 'lab' and j % 2:
                mix(at, band(times(.07), 4400, 1400)*exp(-85*times(.07)), .096, .4)
        # A sustained harmony behind the foreground playing.
        pad = 'choir' if name in ('heaven','castle','cavern') else 'strings'
        if not (name == 'menu' and bar < 4):
            for offset in [0, 7, 9, 11]:
                gain = .26 if offset == 0 else .086
                if name == 'heaven':
                    gain *= 1.75
                if sparse and offset > 7:
                    continue
                play(pos, pad if offset else 'strings', base+offset, beat*(beats+.32), gain)
        if name in ('menu','carnival'):
            play(pos,'bass',base,beat*1.86,.48)
            for j in [1,2]:
                for k in [7,9,11]:
                    play(pos+j, 'steam' if name == 'carnival' else 'lute', base+k, beat*.51, .107, {7:-.45, 9:0, 11:.45}[k])
        elif name != 'cavern':
            pattern = [0,3,5,6] if name in ('desert','swamp','forest') else [0,3,4,7]
            if name in ('inferno','lab') or boss:
                pattern = range(8)
            elif sparse:
                pattern = [0,5]
            for j in pattern:
                play(pos+j/2,'bass',base+[0,7,4,7,0,4,7,4][j],beat*.92,.49 if j%4==0 else .26)
        if name in ('road','cavern'):
            drum(pos, 54, .66)
            drum(pos+.32, 62, .35)
        elif name in ('desert','forest','swamp','village'):
            drum(pos, 79, .58, .53)
            if not sparse:
                drum(pos+1.5, 140, .33, .23, .5)
                drum(pos+3, 115, .45)
        elif name not in ('menu','harvest'):
            for j in range(0,beats,2):
                drum(pos+j, 65, .51)
            if name in ('inferno','heaven','harbour','lab'):
                drum(pos+1, 158, .31, .26, .7)
                drum(pos+3, 132, .32, .21, .58)
        if boss:
            for j in range(beats):
                drum(pos+j, 56 if j%2==0 else 122, .58, .3, .58 if j%2 else .13)
                t = times(.102)
                mix(pos+j+.5, band(t, 6100, 1850)*exp(-44*t), .109, .3)
            if i in (3,7):
                for k in [1,2,3]:
                    drum(pos+beats-1+k/4, 174-32*k, .48)
        if name == 'menu' and not i:
            mix(pos,bell(times(5),hz(50)),.23)
        if name == 'harvest' and i%2:
            play(pos+2.5,'comb',base+18,1.15,.23)
        if name == 'heaven' and i%2 == 0:
            play(pos,'brass',base,beat*3,.49)
            play(pos+.5,'choir',base+15,beat*3,.15)
        if name in ('harbour','carnival','swamp','cavern','forest','menu'):
            t = times(beat*beats)
            air = [band(t, 390 if name != 'carnival' else 2050, 250)*sin(pi*t/t[-1])**2 for _ in range(2)]
            mix(pos, np.stack(air, 1), .026)
    x = g.master(g.room(x, 3.8 if sparse else 2.45, .42 if sparse else .27, True),
                 .078 if boss else .071, .46)
    pad = R//2
    audio, y = g.codec(np.pad(x, ((pad, pad), (0, 0)), mode='wrap'), True)
    key = name+('-boss' if boss else '')
    g.check(key, y[pad:-pad], True)
    g.save(key, dict(audio=audio, start=.5, duration=len(x)/R))


if __name__ == '__main__':
    for i, name in enumerate(parts):
        if sys.argv[1:] and name not in sys.argv[1:]:
            continue
        for boss in ([False] if name in ('menu','tutorial') else [False, True]):
            g.rng = np.random.default_rng(121+2*i+boss)
            render(name, boss)
