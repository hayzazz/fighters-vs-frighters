// usage: node tools/balance_bot.js john   (or jane, jones, jaggy, jerome, juno, jragon, jracula, jacques, jasper, jackson, jupiter). Plays one whole run without graphics and prints how many lives it used. Two names joined with a plus (john+jane) = local multiplayer: there a "life" is lost only when both are down, everything else goes by the real rules (revive after a wave, both back after a boss). PICK=hp,dmg = which minor perks it takes (default: any), MAJOR=guard = a major perk it takes whenever it is offered, OWN=1|2|3 = which of the fighter's own it takes after every boss, GIVE=guard = a major perk it has from the start (own = the fighter's own perk). DIFF=easy|normal|hard, SKILL=0..1 (how often it reacts to a blow), BLOCK=0..1 (how often it then blocks instead of getting out of the way), RISE=0..1 (how often it uses the recovery attack), SPEC=0 (no Special attacks)
// a bot that plays like a middling person: it sees things late, dodges most of what it sees, picks sensible attacks. Never dies: every time its health runs out it costs a "life" and it carries on.
const fs=require('fs'),vm=require('vm'); const R=process.env.ROOT||require('path').join(__dirname,'..')+'/';
const stub=()=>new Proxy(function(){},{get:(t,k)=>{ if(k===Symbol.toPrimitive)return()=>0; if(k==='width'||k==='height'||k==='offsetWidth')return 100; if(k==='length')return 0; if(k==='then'||k===Symbol.iterator)return undefined; return stub();},apply:()=>stub(),set:()=>true,construct:()=>stub()});
const els={}, keys={}; const document={querySelectorAll:()=>[],addEventListener(){},getElementById:id=>els[id]||(els[id]=stub()),createElement:()=>stub(),body:stub(),documentElement:stub(),activeElement:null};
const win={document,navigator:{maxTouchPoints:0},screen:{},addEventListener:(n,f)=>{(keys[n]=keys[n]||[]).push(f)},removeEventListener:(n,f)=>{keys[n]=(keys[n]||[]).filter(q=>q!==f)},setTimeout,clearTimeout,setInterval:()=>0,clearInterval(){},requestAnimationFrame(){},Image:function(){setTimeout(()=>this.onload&&this.onload(),0);this.width=0;this.height=0},innerWidth:1280,innerHeight:720,performance:{now:()=>0}};
win.window=win; win.self=win; const ctx=vm.createContext(Object.assign(win,{console,Math,Set,WeakMap,Map,Promise,Array,Object,JSON,setTimeout,setInterval:()=>0}));
const OV=process.env.OV?JSON.parse(process.env.OV):{};
for(const f of ['js/balance.js','js/versus.js','sprites/layouts.js','js/art.js','js/audio.js','js/bgfx.js','js/guide.js','js/compendium.js','js/save.js','js/input.js','js/bot.js','js/game.js']){ vm.runInContext('(function(Math,Object,Array,Set,Map,WeakMap,JSON,window,isFinite,parseInt,Number,String,Promise){'+(f==='js/game.js'&&process.env.TALLY?fs.readFileSync(R+f,'utf8').replace('if (!G.dev) P.hp -= d;','if (!G.dev) { P.hp -= d; const k = G.depth + ":" + (src ? src.type : "?"), T = window.TALLY = window.TALLY || {}; T[k] = (T[k] || 0) + Math.min(d, 1e4) / P.maxHp; }'):fs.readFileSync(R+f,'utf8'))+'\n})(Math,Object,Array,Set,Map,WeakMap,JSON,window,isFinite,parseInt,Number,String,Promise)',ctx,{filename:f}); if(f==='js/balance.js'){ ctx.__ov=OV; vm.runInContext('(()=>{const B=window.BALANCE||BALANCE;const m=(a,b)=>{for(const k in b){if(b[k]&&typeof b[k]==="object"&&a[k]&&typeof a[k]==="object")m(a[k],b[k]);else a[k]=b[k]}};m(B,__ov)})()',ctx); } }
const one=()=>{
 if(win.NBArt)win.NBArt.ready=()=>true;      // there are no pictures to wait for
 const NB=win.NB, fire=(n,code)=>(keys[n]||[]).forEach(f=>f({code,repeat:false,preventDefault(){},stopImmediatePropagation(){},stopPropagation(){}})), names=(process.argv[2]||'john').split('+'), two=names.length>1, SK=+(process.env.SKILL||.72), BLK=+(process.env.BLOCK||.35), RISE=+(process.env.RISE||.6), SPEC=process.env.SPEC!=='0', from=+(process.env.FROM||0);
 fire('keydown','KeyF'); win.NBSave.openAll(); NB.pickDiff&&(NB.G.diff=process.env.DIFF||'normal'); if(two)NB.startDuo(names,'kk');else NB.startRun(names[0]); const ROUTE=(process.env.ROUTE||'').split(',').filter(q=>q!=='').map(Number), way=()=>{ const r=NB.G.route,d=NB.G.depth; if(d>0&&!r.met[d])return; if(ROUTE[d]!=null)r.next=[ROUTE[d]]; NB.G.t=1; NB.choosePlace(Math.floor(Math.random()*r.next.length)); }; way(); for(let i=0;i<90;i++)NB.update(1/30); if(process.env.GIVE)for(const q of NB.players)process.env.GIVE.split(',').forEach(k=>{if(k==='own'){q.uniq++;if(q.id==='jaggy')q.up.dogs++}else if(k==='dog'){if(q.id==='jaggy')return;q.up.dogs++;q.perks.add('dog')}else q.perks.add(k)}); if(from){NB.gotoStage(from,process.env.DEPTH?+process.env.DEPTH:undefined);}
 if(process.env.START){const [k,n]=process.env.START.split(':'),st=NB.G.state;for(let i=0;i<+n;i++){NB.openReward('minor');for(const q of NB.players){if(NB.G.state==='reward')NB.pickReward(NB.G.offers.findIndex(o=>o.id===k))}NB.round=0;NB.G.state=st;}}      // START=dmg:6 = six of a minor perk before the run begins
 const PK=(process.env.PERK||'').split(',').filter(q=>q), LONE=!!process.env.LONE, bare=()=>{ for(let i=0;i<NB.players.length;i++)NB.by(i,()=>{ const P=NB.P; P.perks.clear(); P.uniq=0; P.uniq2=0; P.uniq3=0; P.up.dogs=P.c.startDogs||0; }); for(const k of PK)for(let i=0;i<NB.players.length;i++)if(k==='uniq'){ NB.by(i,()=>{ NB.P.uniq++; if(NB.P.id==='jaggy')NB.P.up.dogs++; }); NB.addPerk(i,'uniq'); } else if(k==='uniq2'||k==='uniq3'){ NB.by(i,()=>{ NB.P[k]++; }); NB.addPerk(i,k); } else NB.addPerk(i,k); if(!PK.length)NB.addPerk(0,'uniq'); }; if(PK.length||LONE)bare();      // PERK=poison = that major perk from the start (uniq = the fighter's first own one, uniq2 and uniq3 = the others; named twice = two of it). LONE=1 = and never another one
 const dt=1/30; let frames=0,lives=0,taken=0,falls=0,revs=0,bossLives=0,bossTaken=0; const life=[],tm=[],share=[],btm=[]; let t0=0;
 // one pair of hands: watches one fighter and presses his keys
 const free0=P=>P.buff>0&&['jones','jacques','jerome'].includes(P.id);
 const WHY={}; let bossT=0;
 const tally=[]; const hands=(i,who)=>{
 const TH=+(process.env.TH||{john:600,jane:140,jones:200,jragon:160,jerome:260,juno:120,jracula:9999,jacques:190,jasper:170,jackson:9999,jupiter:130}[who]||0), seen=new WeakMap(), held={}; let prevHp=NB.players[i].hp;
 const K=two?i?{l:'ArrowLeft',r:'ArrowRight',u:'ArrowUp',d:'ArrowDown',m:'KeyK',g:'KeyL',j:'KeyJ',s:'Semicolon',b:'KeyU'}:{l:'KeyA',r:'KeyD',u:'KeyW',d:'KeyS',m:'KeyF',g:'KeyG',j:'Space',s:'KeyT',b:'KeyE'}:{l:'KeyA',r:'KeyD',u:'KeyW',d:'KeyS',m:'KeyJ',g:'KeyK',j:'Space',s:'KeyL',b:'KeyE'}, want={}; const set=(k,v)=>{want[k]=v}; const flush=()=>{for(const k in K){if(!!want[k]!==!!held[k]){fire(want[k]?'keydown':'keyup',K[k]);held[k]=!!want[k]}want[k]=false}};
 const know=(o,tok)=>{let s=seen.get(o);if(!s||s.tok!==tok){s={tok,t:frames*dt,rt:.18+Math.random()*.2,ok:Math.random()<SK,bl:Math.random()<BLK};seen.set(o,s)}return s.ok&&frames*dt-s.t>s.rt};
 let kite=0,dq=0,dd=1; const room=d=>{const cx=NB.cam?NB.cam.x:0;const q=NB.players[i].x-cx;return d>0?q<860:q>100}; let tap=0,tb=0,dive=false,seq=null,seqT=0,sp_=null,fell=null,guard=0,gd=1; const uses={smelee:0,srange:0,block:0,rise:0}; tally.push(uses);
 return ()=>{
  const P=NB.players[i],G=NB.G,c=P.c; if(P.out){flush();return}
  if(P.hp<prevHp){taken+=prevHp-P.hp; if(!NB.G.vs&&!(NB.G.meet&&NB.G.meet.fight)){const w=share[NB.G.depth]=share[NB.G.depth]||[0,0];w[NB.R&&NB.R.boss?1:0]+=(prevHp-P.hp)/P.maxHp;} if(NB.R&&NB.R.boss)bossTaken+=prevHp-P.hp} if(P.hp<=0||G.state==='dying'){} 
  if(P.hp<=P.maxHp*.02||P.hp<=1){ }
  prevHp=P.hp;
  const foes=NB.enemies.filter(e=>!e.dead&&!(e.spawnT>0)&&!e.cut), t=foes.filter(e=>!e.air&&(!e.isBat||e.swarm)&&(!e.flyer||e.bound||e.fs!=='hover'&&!(e.d.slap&&e.fs!=='slap'))).sort((a,b)=>Math.abs(a.x-P.x)+1.6*Math.abs(a.z-P.z)-Math.abs(b.x-P.x)-1.6*Math.abs(b.z-P.z))[0];
  if(P.state==='down'){ if(!fell){uses.down=(uses.down||0)+1;} if(!fell)fell={ok:Math.random()<RISE,t:.42+Math.random()*.5}; if(fell.ok&&P.t>fell.t&&foes.some(e=>Math.abs(e.x-P.x)<130&&Math.abs(e.z-P.z)<40)){set('m',true);uses.rise++;} flush(); return; } fell=null;
  if(sp_){ set('b',true); if(sp_.n>0)set(sp_.k==='smelee'?'m':'g',true); if(++sp_.n>2){ if(P.act&&P.act.type==='combo')uses[sp_.k]++; sp_=null; } flush(); return; }
  const ranged=who!=='jaggy'&&who!=='jracula', sp=c.moveSpeed, fr=()=>!P.act&&P.y===0&&!P.kn&&!P.latch, eff=P.perks.has('effic')?.75:1, free=P.buff>0&&['john','jane','jaggy','juno','jacques','jackson'].includes(who), can=(k,p)=>SPEC&&fr()&&(free||P.power>=c[k].energy*eff)&&!(c[k].ammo&&P.ammo<c[k].ammo)&&(!P.ready||P.buff>0||who==='jones')&&(P.power<78||P.buff>0)&&Math.random()<p, spec=k=>{sp_={k,n:0};}; let mx=0,mz=0;
  if(['fight','advance','intro'].includes(G.state)){
   // ---- threats
   const T=[];
   for(const e of foes){ const dx=P.x-e.x,dz=P.z-e.z;
    if(e.state==='swing'&&e.swT<(e.sw?e.sw.windup:0)&&e.hb){const reach=e.hb[1]+P.w*.3+10; if(Math.abs(dx)<reach&&Math.abs(dz)<28&&(dx*e.face>-30)&&know(e,'s'+Math.round((frames*dt-e.swT)*5))) T.push({k:'sw',e,left:e.sw.windup-e.swT,ax:dx>=0?1:-1,az:dz>=0?1:-1,nx:reach-Math.abs(dx),nz:28-Math.abs(dz)});}
    if(e.state==='p2cast'&&e.q2&&e.q2.kind==='whirl'&&Math.abs(dx)<190&&Math.abs(dz)<60&&know(e.pc,'w'))T.push({k:'hz',ax:dx>=0?1:-1,az:dz>=0?1:-1,nx:200-Math.abs(dx),nz:66-Math.abs(dz)});
    if(e.state==='mon'&&e.mo){ const m=e.mo,q=m.a,az=dz>=0&&P.z<495||P.z<365?1:-1;
     if((m.k==='whirl'||m.k==='blink'&&m.back)&&Math.abs(dx)<q.radius+50&&Math.abs(dz)<60&&know(m,'w'))T.push({k:'hz',ax:dx>=0?1:-1,az:dz>=0?1:-1,nx:q.radius+60-Math.abs(dx),nz:66-Math.abs(dz)});
     if(m.k==='blink'&&m.gone&&!m.back&&Math.abs(P.x-m.tx)<q.radius+16&&Math.abs(P.z-m.tz)<q.depth+8&&know(m,'b'))T.push({k:'hz',ax:P.x>=m.tx?1:-1,az:P.z>=m.tz?1:-1,nx:q.radius+24-Math.abs(P.x-m.tx),nz:q.depth+12-Math.abs(P.z-m.tz)});
     if((m.k==='flurry'&&m.t>.4||m.k==='cleaver'||m.k==='lunge'&&!m.dn)&&Math.abs(dz)<28&&dx*e.face>0&&know(m,'l'))T.push({k:'ln',ax:0,az,nx:999,nz:30-Math.abs(dz)});
     if((m.k==='swoop'&&m.t<m.w+m.D||m.k==='rock'&&m.t<m.w)&&m.tx!=null&&Math.abs(P.x-m.tx)<64&&Math.abs(P.z-m.tz)<26&&know(m,'s'))T.push({k:'hz',ax:P.x>=m.tx?1:-1,az,nx:80,nz:30-Math.abs(P.z-m.tz)});
     if((m.k==='broom'&&m.t>.55&&!(m.go>0)||m.k==='bash'||m.k==='goldwave'&&!m.on)&&Math.abs(dz)<q.depth+8&&dx*e.face>0&&know(m,'l'))T.push({k:'ln',ax:0,az,nx:999,nz:q.depth+12-Math.abs(dz)});
     if(m.k==='cauldron'&&m.ph!=='go'&&Math.abs(P.z-m.z)<q.depth+8&&know(m,'l'))T.push({k:'hz',ax:0,az:P.z>=m.z&&P.z<495||P.z<370?1:-1,nx:999,nz:q.depth+12-Math.abs(P.z-m.z)});
     if(m.k==='combo'&&m.n<3&&m.t>m.T[m.n]-.42&&Math.abs(dx)<130&&Math.abs(dz)<28&&dx*e.face>-20&&know(m,'c'+m.n))T.push({k:'sw',e,left:m.T[m.n]-m.t,ax:dx>=0?1:-1,az:dz>=0?1:-1,nx:134-Math.abs(dx),nz:30-Math.abs(dz)}); }
    if(e.state==='p2cast'&&e.q2&&e.q2.kind==='reap'&&e.pc.lane&&!e.pc.fired&&Math.abs(dz)<26&&dx*e.face>0&&know(e.pc,'r'))T.push({k:'ln',ax:0,az:dz>=0&&P.z<495||P.z<365?1:-1,nx:999,nz:28-Math.abs(dz)});
    if(e.state==='wind'&&e.cur&&e.cur.a.type==='reach'&&Math.abs(dz)<24&&dx*e.face>0&&Math.abs(dx)<e.cur.a.length+14&&e.wt>.15&&know(e,'q'+Math.round((frames*dt-e.wt)*5)))T.push({k:'ln',ax:0,az:dz>=0&&P.z<495||P.z<365?1:-1,nx:999,nz:26-Math.abs(dz)});
    if((e.state==='wind'&&e.cur&&e.cur.a.type==='charge'&&e.wt>.15||e.state==='charge')&&Math.abs(dz)<34&&dx*e.face>0&&know(e,'c'+Math.floor(e.charges=(e.state==='wind'?(e.lastW>e.wt?(e.charges||0)+1:e.charges||0):e.charges||0))))T.push({k:'ln',ax:0,az:dz>=0&&P.z<490||P.z<370?1:-1,nx:999,nz:38-Math.abs(dz)}); if(e.state==='wind')e.lastW=e.wt;
    if(e.d.hop&&e.state==='leap'&&e.cur.a.dmg>0){const t=e.leapT-e.lt,lx=e.x+e.lvx*t,lz=e.z+e.lvz*t;if(Math.abs(P.x-lx)<e.w*.5+P.w*.5+8&&Math.abs(P.z-lz)<24&&know(e,'o'+Math.round((frames*dt-e.lt)*5)))T.push({k:'hz',ax:P.x>=lx?1:-1,az:P.z>=lz?1:-1,nx:e.w*.5+34-Math.abs(P.x-lx),nz:28-Math.abs(P.z-lz)});}
    if(e.d.loose&&(e.hs==='crouch'||e.hs==='leap'&&!e.hit)&&Math.abs(dx)<290&&know(e,'g'+Math.round((frames*dt-e.ht)*4)))T.push({k:'sw',e,left:.2,ax:dx>=0?1:-1,az:P.z>430?-1:1,nx:99,nz:26});
    if(e.state==='p2cast'&&e.q2.kind==='harvest'){const q=e.pc,z=q.ph==='gone'?q.z:e.z;if((!q.fired&&q.t>.3||q.ph==='gone'&&q.pt>e.q2.wait-e.q2.show||q.ph==='home')&&Math.abs(P.z-z)<30&&know(q,q.fired?'k':'j'))T.push({k:'ln',ax:0,az:P.z>=z&&P.z<495||P.z<365?1:-1,nx:999,nz:32-Math.abs(P.z-z)});}
    if(e.fs==='wind'&&e.d.slap&&Math.abs(dx)<100&&Math.abs(dz)<22&&know(e,'f'+Math.round((frames*dt-e.ft)*5)))T.push({k:'sw',e,left:.3,ax:dx>=0?1:-1,az:dz>=0?1:-1,nx:104-Math.abs(dx),nz:26-Math.abs(dz)});
    if(e.pl&&Math.hypot(P.x-e.pl.tx,(P.z-e.pl.tz)*2)<100&&know(e.pl,'p'))T.push({k:'hz',ax:P.x>=e.pl.tx?1:-1,az:P.z>=e.pl.tz?1:-1,nx:90,nz:44});
    if(e.sl&&Math.hypot(P.x-e.sl.tx,(P.z-e.sl.tz)*2)<110&&know(e.sl,'l'))T.push({k:'hz',ax:P.x>=e.sl.tx?1:-1,az:P.z>=e.sl.tz?1:-1,nx:90,nz:44});
    if(e.aim&&know(e.aim.e||(e.aim.e={}),'a')){const q=e.aim,lz=q.z+q.s/Math.abs(q.c||1)*Math.abs(P.x-q.x);if(Math.abs(P.z-lz)<26)T.push({k:'ln',ax:0,az:P.z>=lz&&P.z<495||P.z<365?1:-1,nx:999,nz:26-Math.abs(P.z-lz)});}
   }
   for(const h of NB.hazards||[]){ if(h.kind==='wave')continue; if(h.kind==='acid'){ if(Math.abs(P.z-h.z)<h.d+5&&P.x>h.x0-20&&know(h,'a'))T.push({k:'hz',ax:0,az:P.z>=h.z&&P.z<495||P.z<370?1:-1,nx:999,nz:h.d+8-Math.abs(P.z-h.z)}); continue; } const hd=h.d||h.r*.42; if(Math.abs(P.x-h.x)<h.r+16&&Math.abs(P.z-h.z)<hd+8&&know(h,'h'))T.push({k:'hz',ax:P.x>=h.x?1:-1,az:P.z>=h.z?1:-1,nx:h.r+18-Math.abs(P.x-h.x),nz:hd+10-Math.abs(P.z-h.z)}); }
   for(const s of (NB.eshots||[])){ if(s.kind==='wpot'){ if(Math.hypot(P.x-s.tx,(P.z-s.tz)*2.2)<s.a.radius+16&&know(s,'b'))T.push({k:'hz',ax:P.x>=s.tx?1:-1,az:P.z>=s.tz?1:-1,nx:s.a.radius+20-Math.abs(P.x-s.tx),nz:s.a.radius*.42+12-Math.abs(P.z-s.tz)}); continue; } if(s.kind==='bshield'){ if(Math.abs(P.x-s.x)<130&&s.y<150&&(P.x-s.x)*s.vx>0&&know(s,'n'+s.n))T.push({k:'sw',e:s,left:.3,ax:Math.sign(P.x-s.x)||1,az:1,nx:60,nz:999}); continue; } if(s.kind==='jackbomb'||s.kind==='boulder'){ if(Math.hypot(P.x-s.tx,(P.z-s.tz)*2.2)<s.r+16&&know(s,'b'))T.push({k:'hz',ax:P.x>=s.tx?1:-1,az:P.z>=s.tz?1:-1,nx:s.r+20-Math.abs(P.x-s.tx),nz:s.r*.42+12-Math.abs(P.z-s.tz)}); continue; } if(s.ph==='gone'){ if(s.pt>s.a.wait-s.a.show&&Math.abs(P.z-s.z)<28&&know(s,'g'))T.push({k:'ln',ax:0,az:P.z>=s.z&&P.z<495||P.z<365?1:-1,nx:999,nz:28-Math.abs(P.z-s.z)}); continue; } const eta=(P.x-s.x)/(s.vx||1e-6); if(eta>0&&eta<.75&&Math.abs(s.z+(s.vz||0)*eta-P.z)<18&&know(s,'e'))T.push({k:'sh',ax:0,az:P.z>=s.z?1:-1,nx:999,nz:20}); }
   const dmgM=c.melee.damage*(1+P.up.dmg);
   const hot=T[0], blk=hot&&hot.k!=='hz'&&P.y===0&&(!P.act||P.act.type==='block'||P.act.fired)&&(seen.get(hot.e||0)||{bl:Math.random()<BLK*.5}).bl;
   if(blk&&!guard)uses.block++; if(blk){guard=.12;gd=hot.k==='sw'?-hot.ax:P.face;} else guard=Math.max(0,guard-dt);
   if(tb>0){ if(tb--!==2)set('b',true); flush(); return; } if(P.perks.has('stoneform')&&!(P.stoneCd>0)&&hot&&P.hp<P.maxHp*.85&&!P.act&&P.y===0&&Math.random()<.4){ tb=3; } if(P.perks.has('lurkfeet')&&!(P.diveCd>0)&&hot&&foes.filter(e=>Math.abs(e.x-P.x)<130&&Math.abs(e.z-P.z)<60).length>=3&&!P.act&&P.y===0&&Math.random()<.4){ set('b',true); set('j',dive=!dive); flush(); return; }
   if(guard>0){ if(P.face!==gd&&!(P.act&&P.act.type==='block'))mx=gd; else set('b',true);      // behind the guard
   } else if(hot&&!(hot.k==='sw'&&hot.e.hp<=dmgM&&hot.left>.24)){ // get out: whichever way is shorter
     const zOK=(hot.az>0?508-P.z:P.z-352)>hot.nz, tx=hot.nx/sp, tz=zOK?hot.nz/(sp*.75):9; if(tx<tz){mx=hot.ax;if(P.dashCd<=0&&hot.nx>40&&P.y===0&&Math.random()<.5){dq=4;dd=hot.ax}}else mz=zOK?hot.az:-hot.az;
   } else if(t){
     const dx=t.x-P.x,dz=t.z-P.z,ad=Math.abs(dx),near=foes.filter(e=>Math.abs(e.x-P.x)<120&&Math.abs(e.z-P.z)<50&&!e.flyer).length, reach=(c.melee.reach||60)+(t.w||30)*.35, boss=foes.find(e=>e.boss&&!e.air);
     const heart=(NB.drops||[]).find(d=>(d.kind==='heart'&&P.hp<P.maxHp*.75||d.kind==='ammo'&&P.ammo<P.ammoMax*.4||d.kind==='mana'&&P.power<P.powerMax)&&Math.abs(d.x-P.x)<320);
     const face=()=>{ if(Math.sign(dx)!==P.face&&ad>4&&!P.act) mx=Math.sign(dx); };
     const je=who==='jerome',jg=who==='jragon', en=P.power, ce=c.range.energy||0, ln=(x0,x1,z)=>foes.filter(e=>!e.flyer&&(e.x-P.x)*P.face>x0&&(e.x-P.x)*P.face<x1&&Math.abs(e.z-P.z)<z).length, low=P.hp<P.maxHp*.5, spare=!(P.ready&&P.buff<=0), line=je?foes.filter(e=>!e.flyer&&Math.sign(e.x-P.x)===Math.sign(dx)&&Math.abs(e.z-P.z)<26&&Math.abs(e.x-P.x)<560).length:0;      // Jerome: his energy is his ammunition
     const hasAmmo=who==='jacques'&&!NB.shots.some(s=>s.type==='anchor')&&(ln(110,470,24)>=2||P.hp>P.maxHp*.5&&near<1)||who==='jones'&&en>=ce||(who==='jragon'||who==='jupiter')&&en>=ce&&(en<70||spare===false)||je&&en>=ce||who==='jasper'&&en>=ce&&(en<60||!spare)||!je&&who!=='jones'&&who!=='jragon'&&P.ammo>0&&c.ammo>0||(who==='jane'&&P.buff>0), mg=who==='jane'&&P.buff>0;
     const ju=who==='juno', nk=P.kn?foes.filter(e=>!e.flyer&&Math.abs(e.x-P.kn.x)<130&&Math.abs(e.z-P.kn.z)<56).length:0, jl=ju?foes.filter(e=>!e.flyer&&Math.sign(e.x-P.x)===Math.sign(dx)&&Math.abs(e.z-P.z)<22&&Math.abs(e.x-P.x)<470).length:0;      // Juno: her kunai goes out along a line of enemies, and she follows it
     const jv=who==='jracula', th=jv?NB.by(i,NB.thirst):0, prey=jv&&foes.some(e=>!e.boss&&(e.x-P.x)*P.face>0&&(e.x-P.x)*P.face<400&&Math.abs(e.z-P.z)<110);
     if(t.hov&&t.y>50&&!free0(P)){ // she hangs in the air: only a jump gets there
       if(P.ready&&P.buff<=0&&!P.act&&who!=='jones'&&P.y===0&&frames%6===0)set('s',true); else { if(ad>46)mx=Math.sign(dx); else face(); if(Math.abs(dz)>12)mz=Math.sign(dz); const rg=ranged&&(P.ammo>0||ce&&en>=ce)&&ad>95&&ad<340&&Math.sign(dx)===P.face; if(Math.abs(dz)<20&&(ad<92||rg)){ if(P.y===0&&!P.act&&frames%14===0)set('j',true); else if(P.y>30)set(ad<100?'m':'g',frames%2===0); } }
     } else if(jv&&P.act&&P.act.mv==='drain'){ set('g',true);
     } else if(jv&&SPEC&&prey&&en>=c.srange.energy&&fr()&&P.hp<P.maxHp*.62&&(near<=2||P.hp<P.maxHp*.3)&&(!P.ready||P.hp<P.maxHp*.35)&&Math.random()<.25){ spec('srange');
     } else if(jv&&near>=3&&can('smelee',.10)){ spec('smelee');
     } else if(who==='jacques'&&near>=(low||free?2:3)&&can('smelee',.10)){ spec('smelee');
     } else if(who==='jacques'&&!t.flyer&&!t.boss&&ad>110&&ad<560&&Math.abs(dz)<16&&Math.sign(dx)===P.face&&t.hp>30&&can('srange',.06)){ spec('srange');
     } else if(who==='jasper'&&near>=(low?2:3)&&can('smelee',.10)){ spec('smelee');
     } else if(who==='jasper'&&(ln(190,420,44)>=2||boss&&ad>180&&ad<400&&Math.abs(dz)<30)&&can('srange',.10)){ spec('srange');
     } else if(who==='jackson'&&(free?foes.filter(e=>!e.flyer&&Math.abs(e.x-P.x)<270&&Math.abs(e.z-P.z)<60).length>=(boss?1:2):near>=(low?2:3))&&can('smelee',free?.2:.10)){ spec('smelee');      // (on horseback it costs nothing and reaches twice as far)
     } else if(who==='jackson'&&!t.boss&&ad>150&&ad<(free?600:300)&&Math.abs(dz)<18&&Math.sign(dx)===P.face&&t.hp>30&&near<1&&can('srange',free?.05:.02)){ spec('srange');
     } else if(who==='jackson'&&!process.env.NOWHIP&&!t.flyer&&Math.abs(dz)<18&&(t.boss?ad>reach*1.05&&(P.dashCd>0&&free||t.state==='swing'||t.state==='wind'):ad>reach*1.05||ln(0,150*(free?2:1),20)>=3)&&ad<150*(free?2:1)&&!(P.act&&P.act.type==='combo')){ if(!P.act)face(); if(Math.sign(dx)===P.face){tap++;set('g',tap%3!==0);}      // the lasso: whoever the hoe does not reach yet, or several in one line
     } else if(who==='jupiter'&&near>=(low?2:3)&&can('smelee',.10)){ spec('smelee');
     } else if(who==='jupiter'&&(ln(10,800,26)>=3||boss&&Math.abs(dz)<20&&!(t.stun>0))&&can('srange',.05)){ spec('srange');
     } else if(who==='john'&&!free&&near>=(low?2:3)&&can('smelee',.10)){ spec('smelee');
     } else if(who==='john'&&ln(30,400,34)>=(free?4:3)&&can('srange',free?.03:.10)){ spec('srange');
     } else if(who==='jane'&&near>=(low?2:3)&&can('smelee',.10)){ spec('smelee');
     } else if(who==='jane'&&ln(110,290,50)>=3&&can('srange',.12)){ spec('srange');
     } else if(who==='jones'&&near>=3&&can('smelee',.10)){ spec('smelee');
     } else if(who==='jones'&&(ln(10,240,46)>=3||ln(10,130,46)>=2&&low)&&can('srange',.06)){ spec('srange');
     } else if(who==='jaggy'&&(near>=3||near>=2&&(low||free))&&can('smelee',.10)){ spec('smelee');
     } else if(who==='jaggy'&&!t.flyer&&ad>90&&ad<400&&can('srange',.05)){ spec('srange');
     } else if(je&&(near>=3||near>=1&&P.hp<P.maxHp*.55)&&SPEC&&fr()&&en>=c.smelee.energy&&spare&&Math.random()<.10){ spec('smelee');
     } else if(je&&line>=+(process.env.LINE||2)&&SPEC&&fr()&&en>=c.srange.energy&&spare&&Math.sign(dx)===P.face&&Math.random()<.10){ spec('srange');
     } else if(jg&&near>=2&&can('smelee',.08)){ spec('smelee');
     } else if(jg&&ln(10,230,40)>=2&&near>=2&&can('srange',.08)){ spec('srange');
     } else if(who==='juno'&&!P.kn&&Math.abs(dz)<9&&ad>70&&Math.sign(dx)===P.face&&!t.pois&&(t.boss||t.hp>130)&&can('srange',.15)){ spec('srange');
     } else if(jv&&th<.3&&!P.act&&ad>70&&ad<620&&Math.random()<.5){ if(Math.abs(dz)>12)mz=Math.sign(dz); else {face(); if(Math.sign(dx)===P.face)set('g',true);}
     } else if(P.kn){ if((P.kn.state==='ground'||nk>=2)&&(nk>=1||near>=1||P.kn.t>.5)&&frames%5===0)set('m',true); if(Math.abs(dz)>14)mz=Math.sign(dz);
     } else if(ju&&jl>=3&&Math.sign(dx)===P.face&&can('smelee',.10)){ spec('smelee');
     } else if(seq){ // Jones: hold the button until the staff is up, then a direction
       set('s',true); seqT+=dt; if(P.act&&P.act.type==='aim'&&seqT>.12){ set({f:P.face>0?'r':'l',b:'m',u:'u',d:'d',l:'g',n:'b'}[seq],true); } if(P.act&&P.act.spell||seqT>1.2)seq=null; mx=mz=0;
     } else if(who==='jones'&&en>=50*eff&&!P.act&&P.y===0&&(near>=2||boss||foes.length>=4)&&frames%6===0){ const n=foes.length, ln=foes.filter(e=>!e.flyer&&(e.x-P.x)*P.face>0&&Math.abs(e.z-P.z)<44).length, can=[...(P.buff<=0?['b']:[]),...(P.chillT<=0&&n>=3?['u']:[]),...(n>=3||boss?['d']:[]),...(ln>=2||boss&&ln?['f']:[]),...(ln>=3||boss&&ln&&!boss.dazeT>0?['l']:[]),...(!(P.leafT>0)&&(low||boss)?['n']:[])]; if(can.length){seq=can[Math.floor(Math.random()*can.length)];seqT=0;}
     } else if(who!=='jones'&&P.ready&&P.buff<=0&&!P.act&&(near>=2||boss||foes.length>=4)&&frames%6===0){ set('s',true);
     } else if(who==='jaggy'&&!(P.cmdCd>0)&&ad<420&&!P.act&&Math.random()<.12){ set('g',true);
     } else if(heart&&near<3&&!mg){ const hx=heart.x-P.x,hz=heart.z-P.z; if(Math.abs(hx)>8)mx=Math.sign(hx); if(Math.abs(hz)>6)mz=Math.sign(hz);
     } else if((process.env.KITE)&&hasAmmo&&!mg&&!P.act&&(kite>0||ad<120)&&!foes.some(e=>!e.flyer&&Math.sign(e.x-P.x)===-Math.sign(dx)&&Math.abs(e.x-P.x)<190&&Math.abs(e.z-P.z)<70)&&room(-Math.sign(dx))){ kite=kite>0?kite-dt:.7; mx=-Math.sign(dx); if(ad>210)kite=0;
     } else if(ranged&&hasAmmo&&(mg||ad>TH)&&ad<(who==='jones'?430:620)){ // shoot when lined up
       if(Math.abs(dz)>(t.boss?22:13)) mz=Math.sign(dz); else { face(); if(Math.sign(dx)===P.face) set('g',true); }
       if(mg&&ad<90) mx=-Math.sign(dx)*.0;
     } else { // close in and hit
       if(ad>reach*.92) mx=Math.sign(dx); else face(); if(Math.abs(dz)>15) mz=Math.sign(dz);
       if(ad<reach*1.05&&Math.abs(dz)<22&&(Math.sign(dx)===P.face||ad<=4)){ tap++; set('m',tap%3!==0); }
     }
   } else { const fl=foes.find(e=>e.flyer); if(fl){ const dx=fl.x-P.x,dz=fl.z-P.z; if(Math.abs(dx)>50)mx=Math.sign(dx); else if(Math.sign(dx)!==P.face)mx=Math.sign(dx); if(Math.abs(dz)>12)mz=Math.sign(dz); if(Math.abs(dx)<90&&Math.abs(dz)<20){ if(P.y===0&&frames%20===0)set('j',true); else if(P.y>30)set('m',frames%2===0);} } else if(G.state!=='fight') mx=1; else if(Math.abs(P.x-(NB.camx||P.x))>1)mx=0; }
  }
  if(dq>0){ mx=dq%2?0:dd; mz=0; dq--; }      // two quick taps = a dash
  if(mx>0)set('r',true); if(mx<0)set('l',true); if(mz>0)set('d',true); if(mz<0)set('u',true); flush();
 }};
 const team=names.map((n,i)=>hands(i,n));
 let dph='',lm=null; const road={},roadT=[]; const duels=[],meets=[];
 while(frames<30*60*60 && NB.G.state!=='over'){
  const si=NB.G.depth; if(NB.G.state==='map'&&NB.G.way<0)way(); const duel=NB.G.vs; if(process.env.MEET&&NB.G.state==='map'&&si>0&&!NB.G.route.met[si]){const [k,w]=process.env.MEET.split(':');NB.G.route.meet=k;NB.G.route.mon=k==='monster'?w||NB.G.route.mon||['gargoyle','reaperBoss','murderer','lurker'][Math.floor(Math.random()*4)]:null;}      // MEET=challenger = the same encounter every time
  if(NB.G.state==='meet'){ NB.meetPick(process.env.SHY?1:Math.random()<.5&&NB.G.meet.kind==='dealer'?1:0); NB.meetPick(0); }      // on the road: he takes everything, the potion every other time. SHY=1 = never
  if(duel){ if(duel.ph!==dph&&duel.ph==='ready'){const c=NB.players[NB.players.length-1];duels.push({d:NB.G.depth,c:c.id,w:null,t:0});} dph=duel.ph; const D=duels[duels.length-1]; for(const q of NB.players)q.ctl={dev:'bot'}; if(duel.ph==='fight')D.t+=dt; if((duel.ph==='ko'||duel.ph==='win')&&D.w===null)D.w=duel.win!==NB.players.length-1?1:0; if(duel.win===NB.players.length-1)duel.win=0; } else { if(NB.G.meet&&NB.G.meet.fight&&NB.G.state==='fight')roadT[si]=(roadT[si]||0)+dt; dph=''; if(NB.G.meet&&NB.G.meet.kind!==lm)meets.push(NB.G.meet.kind); lm=NB.G.meet&&NB.G.meet.kind; for(const h of team)h(); }
  if(NB.G.state==='reward'){ const rv=NB.G.offers.findIndex(o=>o.id==='revive'); if(rv>=0)revs++; const L=NB.G.offers, want=(process.env.PICK||'').split(',').map(q=>L.findIndex(o=>o.id===q)).filter(q=>q>=0); NB.pickReward(rv>=0?rv:NB.G.rewardKind==='minor'&&want.length?want[Math.floor(Math.random()*want.length)]:process.env.OWN&&NB.G.own?+process.env.OWN-1:process.env.MAJOR&&NB.G.rewardKind==='major'&&NB.G.depth<5&&L.some(o=>o.id===process.env.MAJOR)?L.findIndex(o=>o.id===process.env.MAJOR):Math.floor(Math.random()*L.length)); if(LONE)bare(); }
  if(LONE&&frames%30===0&&NB.G.state==='fight'&&NB.players.some(q=>q.perks.size!==PK.filter(k=>!/^uniq/.test(k)).length||q.perks.has('stone')))bare();
  // a lost life: top up instead of dying
  const up=NB.players.filter(q=>!q.out).length; if(process.env.BOSS&&NB.R&&!NB.R.boss&&!NB.G.meet)for(const e of NB.enemies)if(!e.dead&&!(e.spawnT>0))NB.by(0,()=>NB.hurtEnemy(e,1e6,{quiet:true}));      // BOSS=1: the waves fall over by themselves
  NB.update(dt); frames++; if(NB.R&&NB.R.boss&&NB.G.state==='fight'&&!NB.G.vs)btm[si]=(btm[si]||0)+dt; if(process.env.WHY&&NB.R&&NB.R.boss){ for(const q of NB.players){ const b=NB.enemies.find(e=>e.boss),d=(q.ph_||q.hp)-q.hp; if(d>.5){ const k=(b&&b.mo?b.mo.k:b&&b.state||'-')+(q.frogT>0?'/frog':q.numbT>0?'/numb':'')+(q.acT>NB.G.clock-.02&&q.acT-.5>NB.G.clock-.05?'/acid':'')+NB.eshots.filter(s=>Math.abs(s.x-q.x)<110).map(s=>'~'+s.kind).slice(0,1); WHY[k]=(WHY[k]||0)+d; } q.ph_=q.hp; } bossT+=dt; } if(two)falls+=Math.max(0,up-NB.players.filter(q=>!q.out).length);
  if(!duel&&(NB.G.state==='dying'||!two&&NB.P.hp<=0)){ lives++; if(NB.G.meet){const k=NB.G.route.mon||NB.G.meet.kind;road[k]=(road[k]||0)+1;} else { if(NB.R&&NB.R.boss)bossLives++; life[si]=(life[si]||0)+1; } for(const q of NB.players){ q.hp=q.maxHp; q.out=false; q.state='idle'; q.t=0; q.inv=1.5; } NB.G.state='fight'; }
  if(NB.G.depth!==si){tm[si]=(frames*dt-t0);t0=frames*dt; if(process.env.TO&&NB.G.depth>=+process.env.TO)break;}
 }
 tm[NB.G.depth]=frames*dt-t0;
 for(let i=0;i<5;i++)life[i]=life[i]||0; const part=NB.players.reduce((v,q)=>v+(q.maxHp-q.hp)/q.maxHp,0)/NB.players.length;
 console.log(JSON.stringify({tally:win.TALLY&&Object.fromEntries(Object.entries(win.TALLY).map(([k,v])=>[k,+v.toFixed(2)])),bossT:Math.round(bossT),why:process.env.WHY?Object.fromEntries(Object.entries(WHY).sort((a,b)=>b[1]-a[1]).slice(0,12).map(([k,v])=>[k,Math.round(v)])):undefined,who:names.join('+'),falls,revs,bossLives,bossTaken:Math.round(bossTaken),lives:+(lives+part).toFixed(2),taken:Math.round(taken),time:Math.round(frames*dt),path:NB.G.route.path.map(q=>q.i),life,share:share.map(q=>q&&q.map(v=>+v.toFixed(2))),btm:btm.map(q=>Math.round(q||0)),tm:tm.map(x=>Math.round(x||0)),use:tally.map(u=>[u.smelee,u.srange,u.block,u.rise,u.down||0]),state:NB.G.state,kills:NB.stats.kills,meets,road,roadT:roadT.map(x=>Math.round(x||0)),duels:duels.map(q=>[q.d,q.c,q.w,Math.round(q.t)]),maj:NB.players.map(q=>[...q.perks])}));
};
// JOBS=file: many runs in one go, one line of JSON each: [fighter, { settings }]. Much faster than starting node again for every run
setTimeout(()=>{ if(!process.env.JOBS){ one(); process.exit(0); } const base={...process.env};
 for(const l of fs.readFileSync(process.env.JOBS,'utf8').split('\n').filter(q=>q)){ const [who,env]=JSON.parse(l); for(const k in process.env)if(!(k in base))delete process.env[k]; Object.assign(process.env,env); process.argv[2]=who; if(win.TALLY)win.TALLY={}; for(const k of ['KeyA','KeyD','KeyW','KeyS','KeyJ','KeyK','Space','KeyL','KeyE','KeyF','KeyG','KeyT','ArrowLeft','ArrowRight','ArrowUp','ArrowDown','KeyU','Semicolon'])(keys.keyup||[]).forEach(f=>f({code:k,preventDefault(){}})); win.NB.toMenu(); one(); }
 process.exit(0);
},50);

