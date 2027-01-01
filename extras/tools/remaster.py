"""Run in a separate output folder with NumPy and bpy. Builds music packs and PCM masters."""
import base64,sys,os,wave,tempfile
from pathlib import Path
import numpy as np
import grave_audio as g
import stage_music as stages
import aud
R=48000
g.R=stages.R=R
Path('masters').mkdir(exist_ok=True)
def mix(x,sparse,grave,boss):
    # Circular convolution keeps reflections from the last bar under the first.
    n=len(x)
    t=g.times(3.8 if sparse else 2.9 if grave else 2.45)
    f=np.fft.rfftfreq(n,1/R)
    dry=np.fft.rfft(x)
    # Tame subsonics and low-mid buildup, open up the upper harmonics gently.
    dry*= (1-np.exp(-(f/26)**4))*(1-.105*np.exp(-.5*((f-310)/145)**2)+.14*f*f/(f*f+2800**2))
    def reflections(delays):
        ir=(g.band(t,850,1500)+.25*g.band(t,3400,2300))*np.exp(-6*t/t[-1])
        ir[t<.019]=0
        ir/=np.linalg.norm(ir)
        for ms,level in delays:ir[round(ms*R/1000)]+=level
        return np.fft.rfft(ir,n)
    wet=.42 if sparse else .32 if grave else .27
    mid=np.fft.irfft(dry*(1+wet*.64*reflections([(26,.5),(41,-.32),(67,.37)])),n)
    side=np.fft.irfft(dry*reflections([(21,.48),(36,-.34),(57,.29)])*(1-np.exp(-(f/230)**2)),n)
    side*=g.rms(mid)*(.27 if sparse else .21)/g.rms(side)
    y=np.column_stack((mid+side,mid-side))
    y*= (.078 if boss else .071)/g.rms(y)
    # Keep normal transients linear, round just the tallest peaks.
    high=abs(y)>.38
    y[high]=np.sign(y[high])*(.38+.16*np.tanh((abs(y[high])-.38)/.16))
    return y.astype('f')
def render(name,boss):
    key=name+('-boss' if boss else '')
    print('render',key,flush=True)
    grave=name=='grave'
    g.rng=np.random.default_rng(120+boss if grave else 121+2*list(stages.parts).index(name)+boss)
    x=g.score(boss,True) if grave else stages.render(name,boss,True)
    y=mix(x,name in ('road','cavern','village'),grave,boss)
    with wave.open('masters/'+key+'.wav','wb') as w:
        w.setparams((2,2,R,0,'NONE',''))
        w.writeframes(np.rint(y*32767).astype('<i2').tobytes())
    pad=R//2
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'track.mp3'
        sound=aud.Sound.buffer(np.pad(y,((pad,pad),(0,0)),mode='wrap'),R)
        sound.write(str(path),R,2,aud.FORMAT_S16,aud.CONTAINER_MP3,aud.CODEC_MP3,192000,4096)
        decoded=aud.Sound(str(path)).cache().data()
        assert decoded.shape==(len(y)+R,2),decoded.shape
        z=decoded[pad:-pad]
        print(key,len(z)/R,g.rms(z),abs(z).max(),np.corrcoef(z.T)[0,1],flush=True)
        assert .057<g.rms(z)<.089 and abs(z).max()<.7
        g.save(key,dict(audio=base64.b64encode(path.read_bytes()).decode(),start=.5,duration=len(y)/R))
if __name__=='__main__':
    for name in ['grave',*stages.parts]:
        if name=='menu' or (sys.argv[1:] and name not in sys.argv[1:]):continue
        for boss in ([False] if name=='tutorial' else [False,True]):
            if not Path('sounds',name+('-boss' if boss else '')+'.js').exists():render(name,boss)
