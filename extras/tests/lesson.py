"""Plays the whole tutorial with the keyboard, for John and Jane (a new save has nobody else) or whoever is named, and checks that it is offered, can be skipped and ends on the map.   python3 extras/tests/lesson.py [john jaggy ...] [shots=folder]"""
import sys
from common import *
ARG = [a for a in sys.argv[1:] if '=' not in a]; SHOTS = next((a[6:] for a in sys.argv[1:] if a.startswith('shots=')), None); FAILS = []
def ok(name, v, more=''): print('ok  ' if v else 'FAIL', name, more, flush=True); FAILS.extend([] if v else [name])
BOT = r"""()=>{
 const S=window.LESSON.steps, les=()=>NB.G.test&&NB.G.test.les; window.tap=(c,n=4)=>{key(c,true);go(n);key(c,false);go(2)};
 window.walk=(x,z,near=14)=>{let k=0;const h={};const set=(c,v)=>{if(!!h[c]!==v){h[c]=v;key(c,v)}};while(k++<500&&les()&&(Math.abs(NB.P.x-x)>near||Math.abs(NB.P.z-z)>8)){set('KeyD',NB.P.x<x-near);set('KeyA',NB.P.x>x+near);set('KeyS',NB.P.z<z-8);set('KeyW',NB.P.z>z+8);go(1)}for(const c in h)set(c,false);go(2)};
 window.face=x=>{const c=x>NB.P.x?'KeyD':'KeyA';if((x>NB.P.x?1:-1)!==NB.P.face)tap(c,2)};
 const dum=()=>NB.enemies.find(e=>e.d.dummy&&!e.dead&&!(e.spawnT>0)), idle=(m=400)=>{let k=0;while(k++<m&&les()&&(NB.P.act||NB.P.y>0))go(1)};
 window.at=d=>{const e=dum();if(!e){go(20);return null}walk(e.x-d,e.z,8);face(e.x);return e};
 window.once=()=>{const L=les(),s=S[L.i];if(!s){go(5);return}if(L.ok>0){go(10);return}
  if(s.any){go(45);tap('KeyJ');return}
  const far={jane:150,jacques:120,jackson:90,jerome:120}[NB.P.id]||130;
  switch(s.id){
   case 'move':{const q=NB.LMARKS[L.n];walk(q[0],q[1],8);go(3);break}
   case 'jump':tap('Space');idle();break;
   case 'dash':tap('KeyA',2);key('KeyD',true);go(2);tap('KeyO');key('KeyD',false);idle();go(70);break;
   case 'melee':at(44);for(let i=0;i<90;i++){tap('KeyJ',2);if(les()!==L||S[L.i]!==s||L.ok>0)break}idle();break;
   case 'air':at(34);tap('Space',{jane:26}[NB.P.id]||6);tap('KeyJ');idle();go(20);break;
   case 'dashatk':at(150);key('KeyD',true);go(1);tap('KeyO',2);key('KeyD',false);tap('KeyJ');idle();go(60);break;
   case 'range':at(far);tap('KeyK');idle();go(60);break;
   case 'grab':at(30);key('KeyI',true);go(4);tap('KeyD',4);key('KeyI',false);go(25);tap('KeyD',6);go(60);break;
   case 'block':face(L.them.x);key('KeyI',true);go(60);if(!(S[les().i]===s&&!(L.ok>0)))key('KeyI',false);break;
   case 'getup':if(NB.P.state==='down'){go(30);tap('KeyJ')}else go(40);break;
   case 'pick':{const q=L.drops.find(d=>d.t<1e8);if(q)walk(q.x,q.z,6);go(4);break}
   case 'smelee':case 'srange':{at(s.id==='smelee'?46:{jane:190,jasper:170}[NB.P.id]||100);key('KeyI',true);go(4);tap(s.id==='smelee'?'KeyJ':'KeyK',s.id==='srange'&&NB.P.id==='jracula'?70:4);key('KeyI',false);idle();go(70);break}
   case 'ult':if(NB.P.id==='jones'){key('KeyL',true);go(6);tap('KeyD');key('KeyL',false)}else tap('KeyL');go(30);break
  }};
 window.stepNow=()=>{const L=les();return L?S[L.i]?(S[L.i].id||'talk'+L.i):'wait':'-'};
}"""
with P() as p:
    if not ARG or 'menu' in ARG:      # as a player: the offer, by mouse and keyboard, no, yes, skipped in the pause menu
        b, g, er = start(p); vis = lambda s: g.is_visible(s); click = lambda s, t=400: (g.click(s), g.wait_for_timeout(t)); st = lambda: g.evaluate("()=>NB.G.state"); les = lambda: g.evaluate("()=>!!(NB.G.test&&NB.G.test.les)")
        shot = lambda n: SHOTS and g.screenshot(path='%s/%s.png' % (SHOTS, n))
        click('#tPlay'); click('#mdCamp'); click('#select .card[data-id=john]'); ok('a new save: the tutorial is offered', vis('#offer') and st() == 'title'); shot('offer'); g.keyboard.press('Escape'); g.wait_for_timeout(200); ok('Escape goes back to the Fighters', not vis('#offer') and vis('#select'))
        click('#select .card[data-id=jane]'); ok('the first button has the focus', g.evaluate("()=>document.activeElement.id") == 'ofYes'); g.keyboard.press('Enter'); g.wait_for_timeout(2500); ok('yes: it begins with her', les() and g.evaluate("()=>NB.P.id") == 'jane' and vis('#lesson')); shot('begin')
        g.keyboard.press('KeyT'); g.wait_for_timeout(150); ok('no practice menu in it', not vis('#tmenu')); g.keyboard.press('Escape'); g.wait_for_timeout(500); ok('the pause menu can skip it', vis('#pmLesson') and not vis('#pmTest') and not vis('#lesson')); shot('pause'); click('#pmLesson', 700); ok('skipped: the map', st() == 'map' and not les() and not vis('#lesson') and vis('#map') and not vis('#pause')); ok('the campaign counts', g.evaluate("()=>NBSave.runs('jane').played") == 1)
        g.evaluate("()=>NB.toMenu()"); g.wait_for_timeout(300); click('#tPlay'); click('#mdCamp'); click('#select .card[data-id=john]', 700); ok('not offered again', st() == 'map'); ok('no errors on the page', not er, er[:2]); b.close()
        b, g, er = start(p); click('#tPlay'); click('#mdCamp'); click('#select .card[data-id=john]'); click('#ofNo', 700); ok('no: straight to the map', st() == 'map'); g.evaluate("()=>NB.toMenu()"); g.wait_for_timeout(300); ok('no errors on the page', not er, er[:2]); b.close()
    ALL = [] if ARG == ['menu'] else [a for a in ARG if a != 'menu'] or ['john', 'jane']      # (on a new save only these two can be chosen)
    if ALL: b, g, er = page(p); g.evaluate(BOT)
    for h in ALL:
        g.evaluate("h=>{NB.toMenu();NB.startLesson(h);go(5)}", h); seen = []; tries = {}
        for _ in range(170):
            s = g.evaluate("()=>stepNow()")
            if s == '-': break
            if s not in seen:
                seen.append(s)
                if SHOTS: g.evaluate("()=>{go(40);NB.render()}"); g.screenshot(path='%s/%s_%02d_%s.png' % (SHOTS, h, len(seen), s))
            tries[s] = tries.get(s, 0) + 1
            if tries[s] > 14: break
            g.evaluate("()=>once()")
        end = g.evaluate("()=>[NB.G.state,NB.P&&NB.P.id,!!NB.G.test,NB.stats.kills]"); hard = {k: v for k, v in tries.items() if v > 5 and k != 'wait'}
        ok(h, end == ['map', h, False, 0] and len([q for q in seen if q != 'wait']) == 17 and not er, '' if end[0] == 'map' and not hard and not er else (s, hard, end, er[:2])); er.clear()
    if ALL: b.close()
raise SystemExit(1 if FAILS else 0)
