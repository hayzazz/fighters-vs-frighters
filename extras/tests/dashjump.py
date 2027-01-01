"""The dash jump and the attack out of it, for every Fighter (and the werewolf, the spell sword, the horse, Jracula's thirst): further and lower than a jump, the blow lands, minions go up; in Versus a hit lifts the other one and he can be hit again, a guard stops it.
    python3 extras/tests/dashjump.py [picture.png]     with a name it also puts one picture of each into a sheet"""
import io, sys
from common import *
FAILS = []
def ok(name, v, *more):
    if not v: print('FAIL', name, *more); FAILS.append(name)
ALL = 'john jane jones jaggy jerome juno jragon jracula jacques jasper jackson jupiter'.split()
FORMS = [(h, '') for h in ALL] + [('jaggy', 'ult'), ('jackson', 'ult'), ('jacques', 'ult'), ('john', 'ult'), ('jones', 'sword'), ('jracula', 'thirst')]
with P() as p:
    b, g, er = page(p); E = g.evaluate; pics = []
    E("""()=>{NBSave.openAll();
      window.tap=c=>{key(c,1);NB.update(1/60);key(c,0)};
      window.setup=(h,form)=>{NB.toMenu();NB.startRun(h);let q=0;while(NB.G.state!=='fight'&&q++<1500)NB.update(1/60);const P=NB.players[0];P.maxHp=P.hp=1e5;P.x=NB.cam.x+200;P.z=430;P.face=1;NB.enemies.length=0;if(form==='ult'){P.power=P.powerMax;go(2);tap('KeyL');go(110)}if(form==='sword'){P.buff=9;P.swK=1;P.spell='sword'}if(form==='thirst')P.hp=P.maxHp*.05;NB.enemies.length=0;P.act=null;P.dashCd=0;P.x=NB.cam.x+200;P.z=430;P.face=1;return P};
      window.fly=(P)=>{const x=P.x;let top=0,n=0;do{NB.update(1/60);top=Math.max(top,P.y);n++}while((P.y>0||P.vy>0)&&n<200);return [Math.round(P.x-x),Math.round(top),n]}}""")
    for h, form in FORMS:
        n = h + (' ' + form if form else '')
        j = E("""([h,f])=>{const P=setup(h,f);key('KeyD',1);go(2);key('Space',1);const r=fly(P);key('Space',0);key('KeyD',0);return r}""", [h, form])
        d = E("""([h,f])=>{const P=setup(h,f);tap('KeyO');go(3);const on=P.act&&P.act.type;key('Space',1);const r=fly(P);key('Space',0);return [...r,on,!!P.leap]}""", [h, form])
        a = E("""([h,f])=>{const P=setup(h,f);const e=NB.spawnEnemy?NB.spawnEnemy('zombie',P.x+330,P.z):null;tap('KeyO');go(3);tap('Space');go(5);const l=!!P.leap;tap('KeyJ');const at=!!(P.act&&P.act.leap),x=P.x;let shown='',k=0;while(P.act&&k++<90){NB.update(1/60);if(P.act&&P.act.fired&&!shown){NB.render();shown=P.shown[0]+' '+P.shown[1]}}return [l,at,shown,k,Math.round(P.x-x)]}""", [h, form])
        print(f'{n:15s} jump {j}   dash jump {d}   attack {a}')
        ok(n + ': further than a jump', d[0] > j[0] * 1.25); ok(n + ': lower than a jump', d[1] < j[1] * .75); ok(n + ': attack starts', a[0] and a[1]); ok(n + ': own pictures', a[2].startswith('djatk'), a[2])
        if len(sys.argv) > 1:
            for step in (7, 19):
                E("""([h,f,s])=>{const P=setup(h,f);tap('KeyO');go(3);tap('Space');go(5);if(s>9){tap('KeyJ');let k=0;while(P.act&&!P.act.fired&&k++<60)NB.update(1/60);go(2)}else go(s);NB.render();window.PX_=P.x-NB.cam.x}""", [h, form, step]); x = E("()=>PX_"); im = E("()=>document.getElementById('game').toDataURL()"); pics.append((x, im))
    for x in ALL:      # Versus: hit, juggle, guard
        r = E("""h=>{const V=()=>{NB.startVersus({mode:'bot',watch:true,level:'normal',need:1,stage:0,picks:[{id:h,skin:0},{id:h==='john'?'jane':'john',skin:0}]});const v=NB.G.vs;let n=0;while(v.ph!=='fight'&&n++<900)NB.update(1/60);const [p,q]=NB.players;for(const o of [p,q]){o.brain={};o.hp=o.maxHp}return [p,q]};
          const T=NBBot.think;let plan=()=>({ax:0,az:0});NBBot.think=(b,v)=>plan(v);const out=[];
          for(const guard of [0,1]){const [p,q]=V();let k=0,hit=0,air=0,flew=0;p.x=NB.cam.x+300;q.x=p.x+230;p.z=q.z=430;p.face=1;q.face=-1;
            plan=v=>{const o={ax:0,az:0};if(v.me===q){o.block=!!guard;return o}if(k===12)o.dash='r';if(k===17)o.jump=true;if(k>21&&k<36)o.melee=k%2===0;return o};
            const hp=q.hp;for(k=0;k<90;k++){NB.update(1/60);if(p.leap)flew=1;if(q.hp<hp)hit=1;if(q.jug&&q.y>4)air++}out.push([flew,hit,air,Math.round((hp-q.hp)/q.maxHp*1000)/10])}NBBot.think=T;return out}""", x)
        print(f'Versus {x:9s} open {r[0]}   guard {r[1]}'); ok(x + ' Versus: hits and lifts', r[0][1] and r[0][2] > 15, r); ok(x + ' Versus: a guard stops it', r[1][2] == 0 and r[1][3] < r[0][3] * .5, r)
    if pics:
        import base64; from PIL import Image
        S = Image.new('RGB', (6 * 260, ((len(pics) + 5) // 6) * 190))
        for k, (x, d) in enumerate(pics): im = Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB'); x0 = int(max(0, min(im.width - 260, x - 110))); S.paste(im.crop((x0, 290, x0 + 260, 480)), (k % 6 * 260, k // 6 * 190))
        S.save(sys.argv[1])
    ok('no errors', not er, er[:3]); print('failures', len(FAILS)); b.close()
sys.exit(bool(FAILS))
