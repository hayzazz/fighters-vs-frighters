"""Wild button mashing: every Fighter in every stage given, all three waves (every Fighter another one) and boss, with half of all perks and his skills (in the waves all ten, against the boss one way through the tree). Must end with 0 crashes.   python3 extras/tests/soak.py castle carnival     (all stages take about 40 minutes)"""
import sys
from common import *
HE = 'john jane jones jaggy jracula jasper jackson juno jacques jragon jerome jupiter'.split(); WHO = [a for a in sys.argv[1:] if a in HE] or HE; S0 = [a for a in sys.argv[1:] if a not in HE] or ['grave']      # (names of Fighters as well: only those, to run several parts at once)
with P() as p:
    b,g,er=page(p); E=g.evaluate
    E("()=>{window.ST=id=>BALANCE.stages.findIndex(s=>s.id===id);window.ks=['KeyJ','KeyJ','KeyK','KeyL','KeyI','KeyO','Space','Space','KeyA','KeyD','KeyW','KeyS'];window.H=['john','jane','jones','jaggy','jracula','jasper','jackson','juno','jacques','jragon','jerome','jupiter'];window.pick=a=>a[Math.floor(Math.random()*a.length)];window.MJ=BALANCE.perks.major.map(q=>q.id);NBSave.openAll()}")
    bad=0; n=0
    for i,s in enumerate(S0):
        for hi in [HE.index(h) for h in WHO]:
          for boss in (0,1):
            r=E("""([s,hi,boss,k])=>{const h=H[hi];try{NB.toMenu();NB.startRun(h);go(5);NB.gotoStage(ST(s),1);let q=0;while(NB.G.state!=='fight'&&q++<1500)NB.update(1/60);const P=NB.players[0];const W=['demon','angel','celestial'];MJ.forEach((m,j)=>{if(!W.includes(m)||m===W[(hi+k)%3])if(boss||(j+hi+k)%2)NB.givePerk(P,m)});const L=BALANCE.skillTree,M=BALANCE.skills[h],A=Object.keys(M);let at=pick(L.rows[0]);const way=[at];for(let i=0;i<3;i++)way.push(at=pick(L.links[at]));NB.setSkills(0,(boss?way:A).map(a=>M[a].id));if(boss){NB.enemies.length=0;NB.startBossFight()}else{NB.round=hi%3;NB.startRound()}
              for(let f=0;f<1000;f++){P.hp=Math.max(P.hp,P.maxHp*.5);P.power=P.powerMax;if(f%47===0){key('KeyJ',0);key('KeyK',0);NB.update(1/60);key('KeyJ',1);key('KeyK',1)}else if(f%6===0){const c=ks[Math.floor(Math.random()*ks.length)];key(c,Math.random()<.6)}if(f===350)for(const e of NB.enemies)if(e.boss&&!e.limb)e.hp=Math.min(e.hp,e.maxHp*.5);NB.update(1/60);if(f%5===0)NB.render();if(NB.G.state!=='fight')break}for(const c of ks)key(c,0);return ''}catch(e){for(const c of ks)key(c,0);return h+' '+s+' '+boss+' '+(e.stack||e).slice(0,260)}}""",[s,hi,boss,i]); n+=1
            if r: bad+=1; print(r,flush=True)
    print('runs',n,'crashes',bad,er[:3]); b.close()
