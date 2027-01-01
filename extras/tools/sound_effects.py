"""Render the remaining cues with the same acoustic space and master as Gloomy Grave."""
import json
import subprocess
import numpy as np
import grave_audio as g
from grave_audio import R, times, band, pi, sin, exp, rms, bell

data = json.loads(subprocess.check_output(['node', 'extras/tools/sound_cues.cjs']))
vowels = data['vowels']
cues = data['cues']
steel = set('katana ghostBlade impale rusty energySword axe kunai kunaiBig nick starThrow starHit kunaiThrow kunaiLand kunaiGrab dashcut goldblade goldcut hammerHit rapier rapierBig pierce anchorThrow anchorHit anchorLand anchorGrab anchorSwing scythe scytheWhirl hoe hoeBig till onMetal clank clink shieldBounce'.split())
wood = set('onWood staffHit woodSwing staff staffBig rifleSwing book bookBig crack lever hoof clack clip creak'.split())
liquid = set('onSlime wetClaw tentacle gulp spit acid gurgle squelch labHit tide'.split())
electric = set('volt voltBig voltHit joltcast joltHit joltstrike joltbeam zap electricDash strike thunder boltcharge laser'.split())
hot = set('burn fireSmall fireball flames pillar firebeam firehum fuse gas'.split())
glass = set('frost blizzard iceburst shatter labThrow labHit clip clink hexed jingle'.split())
guns = set('rifle machinegun pistol flintlock'.split())
chimes = set('ready reward pick heal pickup click stage wave over win holy spirit raise jutsu faith soulcall heaven chant gong bellToll nature spiritGuard'.split())
impacts = set('slap staffHit maul impale grasp snatch nip bite nick starHit kunaiLand dashcut goldcut dartHit gustHit stoneBurst hammerHit holyhit rake chop crack pock grenade strike shieldBounce boxhop clack pierce anchorHit anchorLand voltHit joltHit joltstrike smack labHit iceburst till lashHit hoof ko'.split())
frequent = set('step katana claw clawBig staff rifleSwing axe kunai nick rapier pierce rake chop crack pock machinegun rifle bow starThrow staffHit onBone onMetal onStone onSlime coldClaw volt joltHit hoe'.split())


def vocal(s, o, v):
    # Render continuous resonances through the syllable boundaries.
    t = times(max(a[0]+a[1] for a in s)+.14)
    knots, pitch, mouth = [], [], []
    env = np.zeros_like(t)
    for syllable in s:
        start, d, f1, f2, a, b, gain = (syllable+[None,None])[:7]
        knots += [start, start+d]
        pitch += [f1, f2]
        mouth.extend([vowels[a], vowels[b or a]])
        env += (gain or 1)*np.interp(t-start, [0, min(.04,d*.25), d*.8, d+.088],
                                     [0, 1, .86, 0], left=0, right=0)
    f = np.interp(t, knots, pitch)*v
    f *= 1+min(.11,o.get('jit',14)/1800)*band(t, 22, 18)
    f *= 1+o.get('vibd',40)/1731*sin(2*pi*o.get('vib',0)*t)
    phase = 2*pi*np.cumsum(f)/R
    centers = [np.interp(t, knots, c)*o.get('size',1) for c in zip(*mouth)]
    x = (.32+o.get('body',.35)*.32)*sin(phase) + o.get('sub',0)*sin(phase*.5)
    x += o.get('fifth',0)*sin(1.499*phase)
    for k in range(2, min(42, int(4300/max(30,min(pitch)))+2)):
        amp = sum(weight*exp(-((k*f-center)/width)**2)
                  for center, width, weight in zip(centers, (110,151,210), (1,.71,.31)))
        x += amp*sin(phase*k+.16*sin(phase))*k**(-.33)
    if o.get('growl'):
        x *= .8+o.get('rattle',.4)*(.59*sin(2*pi*o['growl']*t)+.33*band(t,38,17))
    x += o.get('breath',.3)*.19*band(t, 1420, 990)
    y = np.tanh(x*o.get('drive',1.4))*env
    for start, d, f, strength in o.get('hiss',[]):
        y += strength*band(t, f, .37*f)*exp(-((t-start-d*.45)/(.38*d))**2)
    return y


def texture(t, o, v):
    f = o.get('f', 2000)*v
    last = max(40, o.get('slide',f))
    u = t/t[-1]
    width = min(.88,.64/o.get('q',.85))
    if o.get('buf') == 'rumble':
        return .74*band(t, 82, 59)+.35*band(t, 174, 97)
    if o.get('type') == 'highpass':
        f = max(4700, f)
        last = max(4300, last)
    elif o.get('type') != 'bandpass':
        f *= .55
        last *= .55
    x = np.zeros_like(t)
    for pos in (0,.5,1):
        freq = max(60, min(9200,f*(last/f)**pos))
        x += band(t,freq,max(45,width*freq))*exp(-((u-pos)/.39)**2)
    if o.get('buf') == 'crack':
        sparks = g.rng.random(len(t)) < 110/R
        x *= np.convolve(sparks,exp(-np.arange(185)/49),mode='full')[:len(t)]+.045
    return x


def resonator(name, t, f, o):
    slide = o.get('slide',0)
    # A curved pitch sweep with natural frequency drift.
    end = max(28, f+slide)
    freq = f*(end/f)**(t/t[-1])
    phase = 2*pi*np.cumsum(freq*(1+.009*sin(2*pi*o.get('vib',0)*t)))/R
    if name in chimes and not slide:
        return .74*bell(t, f)+.13*sin(2*pi*f*2.996*t)*exp(-13*t)
    wave = sin(phase)
    if o.get('type') in ('sawtooth','triangle','square'):
        for k in range(2, min(9, int(min(9500, o.get('lp',9500)*1.5)/max(f,end))+1)):
            if o['type'] == 'square' and k%2 == 0:
                continue
            wave += sin(phase*(k+.00045*k*k))*exp(-k*t)/k**1.27
    if name in electric:
        wave = .65*wave+.47*sin(phase+2.4*sin(phase*2.03)*exp(-6*t))
    return wave


def render(name, events, variant):
    v = [1,.952,1.054][variant]
    layers = []
    send = .11
    for event in events:
        o = event['o']
        send = max(send, o.get('send',0)*.43)
        if event['kind'] == 'voice':
            x = vocal(event['s'],o,v)
        else:
            t = times(max(.012,event['d']))
            if event['kind'] == 'noise':
                x = texture(t,o,v)*.58
            else:
                f = event['f']*(1 if name in chimes else v)*2**(o.get('detune',0)/1200)
                x = resonator(name,t,max(24,f),o)
            attack = min(t[-1]*.8, o.get('attack',.004))
            x *= np.minimum(1,t/max(.0003,attack))*exp(-4.6*np.maximum(t-attack,0)/(t[-1]-attack))
            x *= np.minimum(1,(t[-1]-t)/.008)
        layers.append((round(o.get('t',0)*R), x*o.get('vol',.3)))
    length = max(pos+len(x) for pos,x in layers)
    y = np.zeros(length+round(R*min(.35, .045+send*.43)))
    for pos,x in layers:
        y[pos:pos+len(x)] += x
    y /= rms(y[:length])
    t = times(len(y)/R)
    if name in steel:
        f = (645 if 'anchor' in name else 1720 if 'kunai' in name else 1040)*v
        y += .55*bell(t, f)*exp(-7*t)+.26*band(t, 3100, 1460)*exp(-28*t)
    if name in wood:
        y += sum(sin(2*pi*f*v*t)*exp(-d*t) for f,d in [(234,32),(573,55),(1120,80)])
    if name in liquid:
        for delay in [0,.036,.082]:
            u = np.maximum(t-delay,0)
            y += .85*sin(2*pi*g.rng.uniform(160,360)*u*(1-.6*exp(-55*u)))*exp(-31*u)
    if name in hot or name in electric:
        y += .57*band(t,105 if name in hot else 1350,80 if name in hot else 840)*exp(-4*t/t[-1])
    if name in glass:
        for i in range(5):
            u = np.maximum(t-.019*i,0)
            y += .36*sin(2*pi*g.rng.uniform(2200,5400)*u)*exp(-18*u)
    if name in guns:
        y += 2*band(t,1660,1290)*exp(-49*t)+1.8*band(t,235,112)*exp(-33*t)
        y += .6*band(t,3000,930)*exp(-130*abs(t-.068))
    if name in impacts or name in guns or name.startswith('on') and name not in ('onGhost','onCloth'):
        f = (70 if name in guns or name in ('anchorLand','chop','hammerHit') else 115)*v
        y += 2*sin(2*pi*(f*t+2.12*(1-exp(-94*t))))*exp(-29*t)
        y += .62*band(t,795,573)*exp(-71*t)
    if name in chimes:
        y += .23*band(t,2670,790)*exp(-86*t)
    # A breath or touch at the leading edge keeps long swells responsive.
    y += .055*band(t,565,310)*exp(-75*t)
    y *= np.minimum(t/.00085,1)*np.minimum(1,(t[-1]-t)/.025)
    y = g.room(y,.46,send)
    y *= np.minimum(1,(t[-1]-t)/.025)
    target = .12 if name.startswith('on') or name in ('tick','click','rain','gale','machinegun','step','breath') else .182
    if t[-1] > 1.7:
        target = .15
    y = g.master(y,target,.69)
    y = np.pad(y, (48, 576+(-(len(y)+48))%576))
    audio, z = g.codec(y,True,64000)
    for _ in range(4):
        if np.max(abs(z)) < .93:
            break
        y *= .8/np.max(abs(z))
        audio, z = g.codec(y,True,64000)
    g.check(name+str(variant),z)
    return audio


if __name__ == '__main__':
    first = json.loads((g.out/'effects.js').read_text().split('bank=')[1].strip()[:-1])
    bank = {}
    for index,(name,takes) in enumerate(cues.items()):
        if name in first:
            continue
        g.rng = np.random.default_rng(1200+index)
        count = 3 if name in frequent else 2
        bank[name] = [render(name,takes[i],i) for i in range(count)]
    g.save('ensemble',bank)
