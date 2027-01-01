"""Apply the reviewed takes after generating the base banks. Run from repo root."""
import json
import numpy as np
import grave_audio as g
from grave_audio import R, band, times, pi, sin, exp

# seconds, centre of the moving air band, nominal level
air = dict(bladeAir=(.18,2900,.115), bladeWide=(.26,2350,.13), bladeDive=(.16,3300,.11),
           swordThrow=(.26,2650,.12), swordSpin=(.16,2850,.11), 
           airPunch=(.14,640,.082), rifleAir=(.235,430,.095), slide=(.31,390,.09),
           staff=(.21,510,.095),staffBig=(.29,390,.105), bookAir=(.23,820,.092),
           bookBig=(.29,710,.1), clip=(.17,980,.076),hoe=(.235,790,.078),
           hoeBig=(.29,670,.084), vanishAir=(.36,580,.082),emberHit=(.34,320,.093))
# weight and edge of the impact
hits = dict(cut=(135,1),maul=(108,.78),rake=(138,.9),nick=(164,1.1),pierce=(145,1.12),
            chop=(83,.92),till=(119,.85),starHit=(165,.45),thunk=(110,.44),
            wolfStab=(104,.38), petBite=(130,.81), bladeStab=(98,1.12), fang=(121,.82),
            staffHit=(92,0),crack=(82,0),deepKick=(74,0),bookThud=(69,0))
voices = dict(cryJohn=158,cryJane=239,cryJones=127,cryJaggy=134,cryJerome=179,
              cryJacques=105,dragonWin=87,mummyCall=102,bark=159,wolfhowl=325,packHowl=238)


def voice(n,k):
    wolf = n in ('wolfhowl','packHowl')
    dog = n == 'bark'
    moan = n == 'mummyCall'
    d = 1.78 if wolf else .32 if dog else .97 if moan or n=='cryJones' else .61
    t = times(d)
    u = t/d
    contour = ([.52,.88,1,1.03,1,.93,.78,.58] if wolf else
               [.7,1.42,1.09,.8,.61,.56] if dog else
               [.74,.95,1.06,1,.96,.85,.69] if moan else [.72,1.14,1.06,1,.97,.87,.63])
    f = voices[n]*k*np.interp(u,np.linspace(0,1,len(contour)),contour)
    f *= 1+.018*sin(32*t)+.007*band(t,32,24)
    phase = 2*pi*np.cumsum(f)/R
    opening = np.interp(u,[0,.16,.4,.72,1],[.12,1,.93,.79,.15])
    tract = dict(cryJane=1.16,cryJerome=1.06,cryJacques=.89,dragonWin=.78,bark=.83).get(n,1)
    vowels = [(370+410*opening,98,1),(970+310*opening,128,.62),(2660-230*u,208,.32),(3350,265,.16)]
    if wolf or moan or dog:
        vowels = [(412+178*opening,135,1),(820+140*opening,165,.48),(1910,255,.17)]
    y = np.zeros_like(t)
    for h in range(1,int(8800/max(f))):
        amp = sum(w*exp(-.5*((h*f-centre*tract)/width)**2) for centre,width,w in vowels)
        y += sin(h*phase+.12*h**1.38)*(.24+amp*3.8)/h**.98
    if wolf:
        y = .62*y+sin(phase)+.31*sin(phase*2)
    rough = .56 if dog or n=='dragonWin' else .24 if moan else .046
    y *= 1+rough*(sin(phase*.5)+.47*band(t,74,38))
    y = np.tanh(y*.94)+(.022+.084*u**5)*band(t,1570,960)
    if dog:
        y += .22*band(t,640,390)
    env = np.interp(u,[0,.018,.13,.53,.81,1],[.06,.3,1,.88,.55,0])
    if dog:
        env = (1-exp(-t*290))*exp(-11*t)
    if n=='cryJones':
        env *= np.interp(u,[0,.18,.23,.31,.43,.47,.56,1],[1,1,.07,.96,.87,.11,1,1])
    return y*env,.156


def make(n,k):
    if n in voices:
        return voice(n,k)
    if n in air:
        d,f,level = air[n]
        t = times(d)
        u = t/d
        y = sum(band(t,f*k*(1.63-.21*i),f*.26)*exp(-33*(u-i/6)**2) for i in range(7))
        return (y+.21*band(t,f*1.9,f*.64))*(.044+sin(pi*u)**2)*exp(-u),level
    if n in hits:
        f,edge = hits[n]
        t = times(.32 if f<100 else .235)
        body = sin(2*pi*k*f*(t+.019*(1-exp(-98*t))))*exp(-t*21)
        y = body+.49*band(t,255,145)*exp(-29*t)
        y += band(t,1520,790)*exp(-175*t)*(.52+edge)
        if edge:
            y += edge*band(t,3890,1700)*(exp(-110*t)+.43*exp(-((t-.028)/.014)**2))
            y += .65*band(t,710,331)*exp(-33*t)*(1+.53*sin(462*t+sin(200*t)))
        else:
            y += .34*band(t,470,85)*exp(-31*t)
        return y,.174
    if n=='wolfCommand':
        t = times(.44)
        f = np.interp(t,[0,.06,.22,.33,.44],[1410,2080,1980,2380,1860])
        return (sin(2*pi*np.cumsum(f*k)/R)+.088*band(t,2200,370))*(.06+sin(pi*t/.44)),.119
    if n=='skyStrike':
        t = times(.49)
        y = band(t,3920,1640)+.58*band(t,1430,710)
        return y*exp(-10*t)*(.69+.47*sin(163*t+sin(63*t)))+.25*sin(8100*t+16*sin(277*t))*exp(-9*t),.142
    assert n in ('blast','graveSlam','earthRoll')
    t = times(dict(blast=1.12,graveSlam=.9,earthRoll=1.24)[n])
    f = dict(blast=59,graveSlam=46,earthRoll=68)[n]*k
    y = sin(2*pi*f*(t+.04*(1-exp(-65*t))))*exp(-8*t)
    y += .74*band(t,106,49)*exp(-3.9*t)+.58*band(t,360,210)*exp(-7*t)
    y += band(t,2530,1640)*(exp(-58*t)+.23*exp(-12*t))
    for at in g.rng.uniform(.035,.76,22):
        y += .19*band(t,1150,590)*exp(-((t-at)/.011)**2-3*at)
    if n=='earthRoll':
        y *= 1+.4*sin(32*t)
    return y,.158


def rebuild():
    banks = {b:json.loads((g.out/(b+'.js')).read_text().split('bank=')[1].strip()[:-1])
             for b in ('effects','ensemble')}
    # Keep original takes for skills and enemies that share a revised attack.
    for alias, original in {'skillCut': 'cut', 'rootChop': 'chop', 'hookPierce': 'pierce', 'clawHit': 'rake', 'ripHit': 'maul'}.items():
        b = banks['effects' if original in banks['effects'] else 'ensemble']
        b.setdefault(alias, b[original])
    for n in [*air,*hits,*voices,'wolfCommand','skyStrike','blast','graveSlam','earthRoll']:
        b = banks['effects' if n in banks['effects'] else 'ensemble']
        takes = []
        for i in range(len(b.get(n,[0,1]))):
            g.rng = np.random.default_rng([i,*n.encode()])
            x,level = make(n,[.974,1.033,1][i])
            x = g.room(x,.32,.088 if n in air else .14)
            x = g.master(x,level,.72)
            x *= np.clip(np.arange(len(x))/14,0,1)*np.clip(np.arange(len(x))[::-1]/410,0,1)
            x = np.pad(x,(48,576+(-(len(x)+48))%576))
            data,y = g.codec(x,True,96000)
            g.check(n,y)
            takes.append(data)
        b[n] = takes
    for b,data in banks.items():
        g.save(b,data)


if __name__ == '__main__':
    rebuild()
