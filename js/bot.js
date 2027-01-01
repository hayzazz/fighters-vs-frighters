/* FIGHTERS VS FRIGHTERS - the computer's fighter in Versus. window.NBBot
     make(level)          a head: level = one of BALANCE.versus.bot
     think(head, view, dt) what it presses this frame: { ax, az, melee, range, block, special, ult, jump, dash: 'l' 'r' 'u' 'd' }. A Special attack is block + melee or block + range
   It plays by the rules: it sees the other fighter as he was `react` seconds ago, presses the same buttons a player has and pays for everything. view = { me, foe, shots, aoes (the other one's), mine (its own shots), time, zmin, zmax, x0, x1, ult } */
(function () {
'use strict';
const rnd = (a, b) => a + Math.random() * (b - a), chance = p => Math.random() < p, sgn = v => v < 0 ? -1 : 1, clamp = (v, a, b) => v < a ? a : v > b ? b : v;
/* how each of them likes to fight. near = the distance at which a combo is started, keep = where he likes to stand while he waits, shoot = how fond he is of his ranged attack, rush = of dash attacks, leap = of jumping in, sm / sr / ult = when the Special melee attack / the Special ranged attack / the Ultimate is worth it (d = distance, dz = depth, m = me, f = the other one as seen) */
const STYLE = {
  john:    { near: 78, keep: 210, shoot: .35, rush: .5,  leap: .25, sm: (d, dz) => d < 88 && dz < 40, sr: (d, dz) => d > 50 && d < 380 && dz < 14, ult: d => d < 280, ultRange: 190 },
  jane:    { near: 66, keep: 380, shoot: .85, rush: .45, leap: .12, sm: (d, dz) => d < 84 && dz < 34, sr: (d, dz) => d > 110 && d < 270 && dz < 34, ult: d => d < 520 },
  jones:   { near: 70, keep: 300, shoot: .6,  rush: .45, leap: .12, sm: (d, dz) => d < 135 && dz < 42, sr: (d, dz) => d < 270 && dz < 38, ult: () => true },
  jaggy:   { near: 66, keep: 150, shoot: .9,  rush: .6,  leap: .25, sm: d => d < 150, sr: (d, dz, m, f) => d > 80 && d < 560 && dz < 90 && f.y < 10, ult: d => d < 320 },
  jerome:  { near: 68, keep: 270, shoot: .7,  rush: .45, leap: .1,  sm: (d, dz, m) => d < 105 && dz < 44 || m.hp < m.maxHp * .7 && d > 260, sr: (d, dz) => d > 80 && d < 620 && dz < 16, ult: () => true },
  juno:    { near: 58, keep: 260, shoot: .55, rush: .55, leap: .3,  sm: (d, dz) => d > 130 && d < 400 && dz < 16, sr: (d, dz, m, f) => d > 70 && dz < 10 && !f.pois, ult: () => true },
  jragon:  { near: 96, keep: 260, shoot: .6,  rush: .5,  leap: .12, sm: (d, dz) => d < 98 && dz < 46, sr: (d, dz) => d > 60 && d < 230 && dz < 30, ult: (d, m, f) => f.y < 5 },
  jracula: { near: 64, keep: 170, shoot: .5,  rush: .55, leap: .2,  sm: (d, dz) => d < 96 && dz < 42, sr: (d, dz) => d > 50 && d < 210 && dz < 22, ult: () => true },
  jacques: { near: 74, keep: 250, shoot: .55, rush: .5,  leap: .15, sm: (d, dz) => d < 128 && dz < 38, sr: (d, dz, m, f) => d > 90 && d < 500 && dz < 16 && f.y < 60, ult: d => d < 260 },
  jasper:  { near: 60, keep: 300, shoot: .75, rush: .4,  leap: .12, sm: (d, dz) => d < 108 && dz < 40, sr: (d, dz) => d > 170 && d < 330 && dz < 26, ult: () => true },
  jackson: { near: 76, keep: 180, shoot: .55, rush: .5,  leap: .15, sm: (d, dz) => d < 122 && dz < 40, sr: (d, dz, m, f) => d > 110 && d < 310 * (m.buff > 0 ? 1.5 : 1) && dz < 20 && f.y < 60, ult: d => d < 420, whip: 128 },
  jupiter: { near: 70, keep: 290, shoot: .7,  rush: .45, leap: .12, sm: (d, dz) => d < 104 && dz < 38, sr: (d, dz) => d > 60 && dz < 14, ult: () => true }
};
// how far away each Special attack is still dangerous: [distance, depth]. (Not in the list: what comes as a shot or as a cloud is judged further down)
const FAR = { whirl: [112, 62], swordthrow: [560, 28], tornado: [330, 52], polekick: [104, 52], firespin: [122, 66], burst: [124, 62], ravage: [400, 200], drain: [235, 40], beam: [900, 24], holybeam: [900, 24], joltbeam: [900, 24], strike: [116, 52], anchorswing: [140, 56], bang: [122, 54], lashes: [140, 56], lasso: [330, 34] }, LINE = { swordthrow: 1, tornado: 1, beam: 1, holybeam: 1, drain: 1, joltbeam: 1, anchorswing: 1, lasso: 1 };
const y0 = s => s.y < 6;
const make = L => ({ L, t: 0, mem: [], plan: null, planT: 0, seen: new WeakMap(), roll: 0, wait: 0, seq: null, side: chance(.5) ? 1 : -1, sway: 0, swayT: 0, tap: 0, lost: null, guard: 0, fall: null, over: 0 });
function see(b, v) {      // remembers what the other one did and looks at what he did `react` seconds ago
  const f = v.foe, a = f.act, w = b.t - b.L.react; b.mem.push({ t: b.t, x: f.x, z: f.z, y: f.y, vy: f.vy, face: f.face, act: a && a.type, lp: !!f.leap, mv: a && (a.mv || a.spell === 'beam' && 'beam'), pois: !!(f.stand && f.stand.pois), ref: a, at: a ? a.t : 0, dur: a ? a.dur : 0, hit: a && a.fired, state: f.state, stun: f.stunT > 0 || f.held, inv: f.inv > 0, hidden: f.hidden, buff: f.buff, id: f.id, hp: f.hp });
  while (b.mem.length > 1 && b.mem[1].t <= w) b.mem.shift(); const s = b.mem[0], p = b.mem[Math.min(b.mem.length - 1, 6)], dt = Math.max(.001, p.t - s.t); return { s, vx: clamp((p.x - s.x) / dt, -260, 260), vz: clamp((p.z - s.z) / dt, -200, 200) };
}
const once = (b, o, p) => { let r = b.seen.get(o); if (!r) { r = { t: b.t, ok: chance(p), way: Math.random() }; b.seen.set(o, r); } return r; };      // every threat is judged once
function think(b, v, dt) {
  const { me, foe } = v, L = b.L, S = STYLE[me.id], c0 = me.c, lash = S.whip ? S.whip * (me.buff > 0 ? c0.special.reach : 1) : 0, out = { ax: 0, az: 0 }; b.t += dt; const { s, vx, vz } = see(b, v); b.planT -= dt; b.wait -= dt; b.tap -= dt; b.swayT -= dt;
  if (me.state === 'down') {      // knocked down: up again with the recovery attack, if he is standing there
    b.plan = null; b.seq = null; b.guard = 0; b.over = 0; if (!b.fall) b.fall = { ok: chance(L.rise), t: rnd(.3, .75) }; if (b.fall.ok && me.t > b.fall.t && Math.abs(s.x - me.x) < 125 && Math.abs(s.z - me.z) < 36 && s.state !== 'down') out.melee = true; return out;
  } b.fall = null;
  if (me.stunT > 0 || me.held) { b.plan = null; b.seq = null; b.guard = 0; return out; }
  // where it believes he is
  let fx = s.x + vx * L.react * .6, fz = clamp(s.z + vz * L.react * .6, v.zmin, v.zmax); if (s.hidden) { if (!b.lost || b.lost.t < b.t) b.lost = { t: b.t + rnd(.5, 1.1), x: clamp(s.x + rnd(-170, 170) * (1.3 - L.aim), v.x0 + 40, v.x1 - 40), z: clamp(s.z + rnd(-50, 50), v.zmin, v.zmax) }; fx = b.lost.x; fz = b.lost.z; } else b.lost = null;
  const dx = fx - me.x, dir = sgn(dx), d = Math.abs(dx), dzs = fz - me.z, dz = Math.abs(dzs), act = me.act, free = !act, ground = me.y === 0, up = foe.jug && foe.state === 'down' && foe.y > 4, foeDown = s.state === 'down' && !up, reach = S.near, ready = me.power >= v.ult - .001, buffed = me.buff > 0, room = q => q > 0 ? me.x < v.x1 - 90 : me.x > v.x0 + 90;
  const lane = q => q > 0 ? me.z < v.zmax - 24 : me.z > v.zmin + 24, away = z0 => { const q = sgn(me.z - z0) || b.side; return lane(q) ? q : -q; };
  // ---- Jones is casting: hold the button, then press a direction
  if (b.seq) {
    b.seq.t += dt; out.special = true; if (act && act.type === 'aim' && b.seq.t > .12) { if (b.seq.k === 'b') out.melee = true; else if (b.seq.k === 'l') out.range = true; else if (b.seq.k === 'n') out.block = true; else if (b.seq.k === 'u') out.az = -1; else if (b.seq.k === 'd') out.az = 1; else out.ax = dir; } if (act && act.spell || b.seq.t > .7) b.seq = null; return out;
  }
  // ---- he has got hold of him: a knee or two, then away with him (towards the nearer edge, where there is no way out)
  if (act && act.type === 'grab') { if (act.ph === 'hold') { if (act.age < .06) b.kn = chance(L.combo) ? 1 + Math.floor(Math.random() * 3) : 0; if (act.n < b.kn) { if (b.tap <= 0) { out.melee = true; b.tap = .1; } } else if (act.age > .2) out.ax = me.x < v.x0 + 200 ? -1 : me.x > v.x1 - 200 ? 1 : act.d && act.d[0] !== '0' ? 0 : me.face; } return out; }
  // ---- Jracula drinks for as long as he can; the flamethrower and the machine gun keep going
  if (act && act.type === 'combo') { if (act.mv === 'drain') out.range = !(act.ph === 'reach' && act.t > .75); if (act.mv === 'flame' && dz > 12) out.az = sgn(dzs); return out; }      // (the fire follows him up and down the street)
  const special = k => { out.block = true; out[k === 'smelee' ? 'melee' : 'range'] = true; b.guard = 0; return out; }, afford = k => { const A = me.c[k]; return !me.anc && !(me.spCd > 0) && (me.power >= A.energy || me.buff > 0 && ['john', 'jane', 'jaggy', 'juno', 'jackson'].includes(me.id)) && !(A.ammo && me.ammo < A.ammo); };
  // ---- what is coming at him?
  let dodge = null, face0 = 0; const keep = (t, q) => { b.guard = Math.max(b.guard, t); face0 = q; return 'guard'; };
  for (const q of v.shots) {
    if ((q.t || 0) < L.react || !q.vx) continue; const eta = (me.x - q.x) / q.vx, wide = (q.hd || 14) + 8, off = Math.abs(q.z + (q.vz || 0) * eta - me.z); if (eta < 0 || eta > .62 || off > wide) continue; const r = once(b, q, L.dodge * (me.act ? .7 : 1)); if (!r.ok) continue;
    if (r.gd == null) r.gd = chance(L.block * (q.splash ? .6 : 1)); if (r.gd && ground && (free || act.type === 'block')) { if (eta < .22) { dodge = keep(.14, q.vx > 0 ? -1 : 1); break; } continue; }
    if (eta < .30 && (wide - off) / (me.c.moveSpeed * .75) > eta) dodge = r.way < .4 && ground && eta > .12 && !q.splash ? 'jump' : 'dash' + (r.way < .75 ? (away(q.z) > 0 ? 'd' : 'u') : (q.vx > 0 ? 'l' : 'r')); else dodge = 'z'; b.dz = away(q.z); break;
  }
  for (const a of v.aoes) {
    if (a.kind === 'lava') { const eta = (me.x - a.x) * a.dir / 640; if (a.t > a.wait && eta > -.02 && eta < .24 && ground && once(b, a, .35 + L.dodge * .65).ok) dodge = 'jump'; }
    else if (a.kind === 'jstrike') { if (a.t > .06 && Math.abs(a.x - me.x) < 64 && Math.abs(a.z - me.z) < 32 && once(b, a, L.dodge).ok) dodge = 'dash' + (me.x < a.x ? 'l' : 'r'); }
    else if (a.kind === 'zap' && a.t > L.react * .5 && Math.abs(a.ox - me.x) < a.rx + 24 && Math.abs(a.oz - me.z) < a.rz && once(b, a, L.dodge).ok) dodge = 'dash' + (me.x < a.ox ? 'l' : 'r');
    else if (a.kind === 'flame' && a.t > L.react && (me.x - foe.x) * a.face > 0 && d < a.len + 40 && dz < a.d + 12 && once(b, a, .3 + L.dodge * .7).ok) { dodge = dz < a.d - 8 && me.dashCd <= 0 ? 'dash' + (away(foe.z) > 0 ? 'd' : 'u') : 'z'; b.dz = away(foe.z); }
    else if (a.kind === 'chant' && a.t > L.react && d < a.r + 20 && d > reach && once(b, a, L.dodge).ok) dodge = 'back';
  }
  if (!dodge && s.ref && !s.stun && !foeDown && b.t - s.t < L.react + .1) {      // his blows. A combo that has begun is judged anew with every blow
    const facing = (me.x - s.x) * s.face > -24, F = s.lp ? [s.act === 'melee' ? 170 : 0, 44] : s.act === 'combo' || s.mv === 'beam' ? FAR[s.mv] || [0, 0] : [s.act === 'melee' ? 125 : s.act === 'getup' ? 100 : s.act === 'dash' ? 210 : s.act === 'dashatk' ? 190 : s.act === 'range' && STYLE[s.id].whip ? STYLE[s.id].whip * (s.buff > 0 ? 1.6 : 1) + 30 : s.act === 'grab' ? 84 : 0, s.act === 'grab' ? 26 : 44];
    if (F[0] && d < F[0] && dz < F[1] && (facing || s.act === 'getup' || s.act === 'combo' && !LINE[s.mv]) && !((s.act === 'melee' || s.act === 'range') && s.hit)) {
      const r = once(b, s.ref, Math.min(1, L.dodge * (free || act.type === 'block' ? 1 : .35) + (act && act.type === 'block' ? .3 : 0)));
      if (r.ok) { if (r.gd == null) r.gd = s.mv !== 'drain' && s.act !== 'grab' && chance(L.block); if (r.gd && ground && (free || act.type === 'block')) dodge = keep(s.act === 'combo' ? .3 : .2, dir); else dodge = r.way < .45 ? 'dash' + (away(s.z) > 0 ? 'd' : 'u') : r.way < .75 ? 'dash' + (dir > 0 ? (room(-1) ? 'l' : 'r') : room(1) ? 'r' : 'l') : r.way < .87 && ground ? 'jump' : 'z'; b.dz = away(s.z); }
    }
  }
  if (!dodge && (s.buff > 0 && (s.id === 'jaggy' || s.id === 'john' || s.id === 'jacques') && !buffed) && d < 230 && !foeDown && !(foe.stunT > 0) && b.plan !== 'flee' && b.planT <= 0 && chance(L.dodge * .5)) { b.plan = 'flee'; b.planT = rnd(.4, .9); }
  if (b.guard > 0) b.guard -= dt; if (dodge === 'guard' || act && act.type === 'block' && (b.guard > 0 || act.lock > 0)) {      // behind his guard: face the danger and wait for it to pass
    out.block = true; const q = face0 || dir; if (me.face !== q) out.ax = q * .3; b.back = b.t + .5; return out;
  }
  const grip = p => d < 74 && dz < 14 && y0(s) && !foeDown && !s.inv && !me.kn && ground && L.grab && chance(p * L.grab), grabs = () => { out.block = false; out.ax = dir * .4; out.melee = out.range = true; return out; };
  if (act && act.type === 'block') { if (b.back > b.t && d < reach + 30 && dz < 30 && !foeDown) { b.back = 0; if (!L.only && afford('smelee') && S.sm(d, dz, me, s) && chance(L.combo * .5)) return special('smelee'); b.plan = 'close'; b.planT = .35; } return out; }      // the danger is over: his turn
  if (dodge) {
    if (dodge.startsWith('dash')) { if (me.dashCd <= 0 && ground && (!act || act.fired && (act.type === 'melee' || act.type === 'range'))) { out.dash = dodge[4]; b.plan = 'after'; b.planT = .22; return out; } dodge = 'z'; if (b.dz == null) b.dz = away(fz); }
    if (dodge === 'jump') { if (ground && free) { out.jump = true; out.ax = chance(.5) ? dir : -dir; b.plan = 'air'; b.planT = .6; return out; } } else if (free) { if (dodge === 'back') out.ax = -dir; else out.az = b.dz; return out; }
  }
  // ---- he has been lifted off his feet: after him, before he lands. Whether it manages to is decided once for every time he goes up
  if (!up) b.jug = null; else if (!L.only && !me.kn) {
    if (b.jug == null) b.jug = chance(L.combo * .8) ? Math.random() : -1; const fd = Math.abs(foe.x - me.x), fdz = Math.abs(foe.z - me.z), q = sgn(foe.x - me.x), done = act && act.fired && !act.air && act.type === 'melee';
    if (b.jug >= 0 && fdz < 34) {
      if (!ground) { out.ax = fd > 26 ? q : 0; if (!act && q === me.face && fd < reach + 20 && Math.abs(me.y - foe.y) < 56) out.melee = true; return out; }
      if ((free || done) && b.jug < .4 && fd < reach + 45 && foe.vy > 60) { out.jump = true; out.ax = q; b.plan = 'air'; b.planT = .6; return out; }
      if ((free || done) && fd > 60 && fd < 260 && me.dashCd <= 0 && me.face === q) { out.dash = q > 0 ? 'r' : 'l'; b.plan = 'rush'; b.planT = .5; return out; }
      if (free) { if (me.face !== q) { out.ax = q * .4; return out; } if (fd < reach + 8 && foe.y < 80) out.melee = true; else if (fd > reach && fdz < 14 && foe.y < 60 && b.jug > .6 && me.id !== 'jacques' && !(me.c.range.energy > me.power) && !(me.c.ammo > 0 && me.ammo < 1)) out.range = true; else out.ax = q; if (fdz > 8) out.az = sgn(foe.z - me.z); return out; }
    }
  }
  // ---- in the middle of something
  const hitting = v.time - (me.landed || -9) < .45 && (foe.stunT > 0 || foe.cN > 0);
  if (act) {
    if (act.type === 'dash') { if (b.plan === 'rush' && b.hopped !== act) { b.hopped = act; b.hop = !act.v && (L.only ? L.only === 'dashleap' : chance(d > 120 ? .6 : up ? .5 : .25)); } if (b.plan === 'rush' && b.hop) { out.jump = act.t > act.dur * .5; return out; } if (b.plan === 'rush') out.melee = b.tap <= 0; if (b.plan === 'rush' && b.tap <= 0) b.tap = .05; return out; }
    if (act.type === 'melee' && !act.air) { if (hitting) { if (b.rolled !== act) { b.rolled = act; b.go = chance(L.combo); } if (b.go) { out.melee = true; if (Math.sign(foe.x - me.x) !== me.face) out.ax = Math.sign(foe.x - me.x); } } else if (d < reach + 10 && dz < 22 && !act.fired) out.melee = chance(.4); }
    if (act.type === 'range' && !act.air && c0.range.hits && hitting) { if (b.rolled !== act) { b.rolled = act; b.go = chance(L.combo); } if (b.go) { if (d < reach) out.melee = true; else out.range = true; if (Math.sign(foe.x - me.x) !== me.face) out.ax = Math.sign(foe.x - me.x); } }      // the lasso is a combo as well
    if (act.type === 'range' && me.id === 'jane' && buffed) { out.range = true; out.az = dz > 6 ? sgn(dzs) : 0; } if (me.y > 0) out.ax = dir * (d > 30 ? 1 : 0); return out;
  }
  if (me.chainT > 0 && hitting && chance(L.combo)) { if (S.whip && d > reach + 6) out.range = true; else out.melee = true; return out; }
  if (me.leap && !ground) {      // a dash jump: strikes as soon as he is in reach
    out.ax = me.leap.dir * .5; if (dz > 8) out.az = sgn(dzs); if (dir === me.leap.dir && (!foeDown || up) && dz < 32 && Math.abs(foe.x - me.x) < reach + 75) out.melee = b.tap <= 0; if (out.melee) b.tap = .05; b.plan = 'after'; b.planT = .3; return out;
  }
  if (!ground && b.over) { if ((me.x - fx) * b.over < 38) out.ax = b.over; else { out.ax = -b.over * .4; if (me.face === -b.over && dz < 30 && me.y < 90) { out.melee = true; b.over = 0; } } return out; }      // over a man behind his guard, to strike him from behind
  b.over = ground ? 0 : b.over; if (!ground) {      // in the air: comes down on him, or fires a shot level with his head
    out.ax = d > 34 ? dir : 0; if (dz > 8) out.az = sgn(dzs); if (me.y < 82 && me.vy < 0 && d < reach + 26 && dz < 30 && !foeDown && dir === me.face) out.melee = true; else if (me.id === 'juno' && me.jumps < 1 && me.vy < 60 && chance(.02)) out.jump = true; return out;
  }
  if (b.wait > 0) return out;
  // ---- the kunai is out there: go to it when he is near it, or fetch it
  if (me.kn) { const k = me.kn, q = Math.abs(fx - k.x); if (q < 100 && Math.abs(fz - k.z) < 48 && !foeDown && !s.inv && (k.state === 'ground' || k.t > .15)) { if (chance(.25 + L.aim * .5)) out.melee = b.tap <= 0; if (out.melee) b.tap = .08; } else if (k.state === 'ground' && k.t > 1.1) { if (chance(.1)) out.melee = true; } if (d < 130) out.ax = -dir; else out.az = dz > 10 ? sgn(dzs) : 0; return out; }
  if (foeDown || s.inv && d < 150) {      // he cannot be hit now. Step back a little, use the time
    if (me.id === 'jerome' && !b.save && !L.only && afford('smelee') && me.hp < me.maxHp * .85 && chance(.2)) return special('smelee'); if (ready && me.id !== 'jones' && !buffed && chance(.08) && S.ult(d, me, s) && me.id !== 'jragon') { out.ult = true; return out; }
    const want = clamp(reach + 60 + (1 - L.aggr) * 90, 90, 220); out.ax = d < want ? room(-dir) ? -dir : 0 : 0; if (chance(.02)) b.side = -b.side; out.az = lane(b.side) ? b.side * .6 : 0; return out;
  }
  // ---- the big things
  if (L.only) { /* no Ultimate */ } else if (me.id === 'jones') { if (me.power >= me.c.spells.cost && !(act) && chance(.05 + L.aggr * .08)) { const can = []; if (dz < 20 && d < 560 && d > 90) can.push('f', 'f'); if (d < 260 && !buffed) can.push('b'); if (s.y < 6 && d > 60) can.push('d'); if (!(me.chillT > 0)) can.push('u'); if (dz < 14 && d > 70 && !foeDown) can.push('l'); if (!(me.leafT > 0) && d > 150) can.push('n'); if (can.length) { b.seq = { k: can[Math.floor(Math.random() * can.length)], t: 0 }; if (me.face !== dir) out.ax = dir; return out; } } }
  else if (ready && !buffed && S.ult(d, me, s) && chance(.03 + L.aggr * .05)) { out.ult = true; return out; }
  // who pays for his attacks out of the same bar as for his Ultimate: from about half full on he often starts to save
  const c = me.c, payer = me.id !== 'jones'; if (payer) { if (me.power < 25 || buffed) b.save = null; else if (b.save == null && me.power > 48) b.save = chance(.6); } const saving = payer && b.save && !buffed;
  if (!saving && s.act !== 'block' || L.only) for (const k of chance(.5) ? ['smelee', 'srange'] : ['srange', 'smelee']) {
    if (L.only && L.only !== k || !afford(k) || !(k === 'smelee' ? S.sm : S.sr)(d, dz, me, s) || !chance(.02 + .07 * L.aim) || me.kn && k === 'smelee') continue; if (me.face !== dir && /range/.test(k) + (me.id === 'juno') > 0) { out.ax = dir * .3; return out; } return special(k);
  }
  if (foe.stunT > .7 && b.dazed !== foe.stunT > .7) { b.plan = d > 110 && d < 300 && me.dashCd <= 0 ? 'rush' : 'close'; b.planT = .8; } b.dazed = foe.stunT > .7;      // blinded by the light: now or never
  if (free && !me.mPrev && !me.rPrev && !L.only && (s.act === 'block' ? grip(.35) : grip(.012))) return grabs();      // a guard does not help against a grab
  if (s.act === 'block' && b.t - s.t < L.react + .1 && d < 170 && !L.only && b.planT <= 0) { const q = Math.random(); if (q < .3 && d < 150 && room(dir)) { out.jump = true; out.ax = dir; b.over = dir; b.plan = 'air'; b.planT = .7; return out; } if (q < .6) { b.plan = 'keep'; b.planT = rnd(.3, .7); } }      // he hides behind his guard: over him, or wait for him to come out
  // ---- otherwise: a plan, for a moment
  const canShoot = me.id === 'jaggy' ? !(me.cmdCd > 0) : c.range.energy ? me.power >= c.range.energy && !saving : c.ammo > 0 ? me.ammo >= 1 || me.id === 'jane' && buffed : c.range.hp ? me.hp > 12 : me.id !== 'jacques' || !v.mine.length && !me.anc, gun = me.id === 'jane' && buffed;
  if (L.only) {      // (only for tools/versus_sim.js: does it pay to do nothing but this?)
    const o = L.only; b.planT = 1; if (b.plan !== 'air' && b.plan !== 'after') b.plan = o === 'rush' || o === 'dashleap' ? me.dashCd <= 0 ? d > 110 && d < 300 ? 'rush' : d <= 110 ? 'keep' : 'close' : 'keep' : o === 'shoot' ? canShoot && d > 90 ? 'shoot' : 'keep' : o === 'leap' ? 'leap' : o === 'smelee' ? d < 110 ? 'keep' : 'close' : o === 'srange' ? 'keep' : 'close'; if (b.plan === 'keep' && o !== 'shoot') { out.ax = d < 150 ? room(-dir) ? -dir : 0 : d > 260 ? dir : 0; return out; }
  }
  if (b.planT <= 0 || !b.plan) {
    b.planT = L.think * rnd(.7, 1.5); if (chance(L.slip * .5)) { b.wait = rnd(.15, .5); b.plan = null; return out; } const far = d > reach + 45, x = Math.random(), low = me.hp / me.maxHp < foe.hp / foe.maxHp - .2 ? .1 : 0;
    const w = { close: L.aggr * (S.keep < 200 ? 1.3 : .8) + low + (buffed && !gun ? .8 : 0), shoot: canShoot && far && d < (lash ? lash + 90 : c.range.maxDistance || 700) ? S.shoot * (gun ? 4 : 1) : 0, rush: far && d < 330 && d > 110 && me.dashCd <= 0 ? S.rush * L.aggr : 0, leap: d > 90 && d < 240 ? S.leap * L.aggr : 0, keep: (1 - L.aggr) * (S.keep > 200 ? 1 : .5) + (S.keep > 250 && d < S.keep * .6 ? .35 : 0) };
    if (!far) { w.close = 1.4; w.keep *= .5; } let sum = 0; for (const k in w) sum += w[k]; let q = x * sum; for (const k in w) { q -= w[k]; if (q <= 0) { b.plan = k; break; } } b.plan = b.plan || 'close'; b.told = false;
  }
  const face = () => { if (me.face !== dir) { out.ax = dir * .3; return false; } return true; }, line = t => { if (dz > t) { out.az = sgn(dzs); return false; } return true; };
  switch (b.plan) {
    case 'flee': out.ax = room(-dir) ? -dir : 0; out.az = lane(b.side) ? b.side : -b.side; if (canShoot && !lash && d > 190 && dz < 12 && face() && chance(.1)) out.range = true; break;
    case 'after': out.ax = d > reach ? dir * .8 : 0; line(12); if (d < reach && dz < 20 && face()) out.melee = true; break;
    case 'air': out.ax = dir; break;
    case 'keep': { const e = d - S.keep; out.ax = Math.abs(e) < 40 ? 0 : e > 0 ? dir : room(-dir) ? -dir : 0; if (b.swayT <= 0) { b.swayT = rnd(.3, .8); b.sway = chance(.6) ? chance(.5) ? 1 : -1 : 0; } out.az = lane(b.sway) ? b.sway : -b.sway; if (canShoot && dz < 10 && d > (lash ? 90 : 130) && (!lash || d < lash) && chance(.04 + S.shoot * .08)) { b.plan = 'shoot'; b.planT = .4; } break; }
    case 'shoot': { if (lash && d > lash) { out.ax = dir; line(12); break; } if (line(gun ? 10 : 8 + (1 - L.aim) * 14) && face()) { out.range = true; if (!gun && !b.told) { b.told = true; b.planT = Math.min(b.planT, .3); } } if (d < reach + 20) b.plan = 'close'; break; }
    case 'rush': { if (!line(14) || !face()) break; if (me.dashCd <= 0 && d < 300 && d > 96) out.dash = dir > 0 ? 'r' : 'l'; else if (d >= 300) out.ax = dir; else b.plan = 'close'; b.planT = Math.max(b.planT, .3); break; }
    case 'leap': if (d > 200) out.ax = dir; else { out.ax = dir; out.jump = true; b.plan = 'air'; b.planT = .7; } line(14); break;
    default: { const want = buffed && S.ultRange || reach; if (d > want - 8) out.ax = dir; else if (d < 24) out.ax = room(-dir) ? -dir : 0; if (dz > 10) out.az = sgn(dzs); if (d < want + 6 && dz < 14 + (1 - L.aim) * 16) { out.ax = 0; if (face()) { if (b.hit !== b.plan || chance(.25 + .5 * L.aggr)) { if (!me.mPrev && !me.rPrev && !L.only && grip(.45)) return grabs(); out.melee = true; } } } }
  }
  return out;
}
window.NBBot = { make, think, STYLE };
})();
