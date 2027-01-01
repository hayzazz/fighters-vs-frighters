/* =====================================================================
   FIGHTERS VS FRIGHTERS - VERSUS BALANCE FILE
   One fighter against another. Every number in here counts in Versus only. The campaign (js/balance.js) never looks at this file, so either can be changed without touching the other.
   Times are in seconds, distances in pixels.
   ===================================================================== */
(() => {
const B = window.BALANCE;
B.versus = {
  /* ---------------- RULES ---------------- */
  allOpen: false,            // true = every fighter can be chosen in Versus from the start. false = the ones you have unlocked in the campaign
  time: 90,                  // seconds a round lasts. When it is over, whoever has more of his health left (in percent) wins it
  rounds: [1, 2, 3], firstTo: 2,      // the choices for "rounds to win", and the one that is set at first
  damage: 0.65,                 // one dial for everything fighters do to each other
  start: { gap: 460 },       // how far apart they stand when a round begins
  energy: { hit: 6, hurt: 0.55, carry: 1 },      // hit = points on the Energy bar for every blow or shot that lands (a fighter can have a powerPerHit of his own). hurt = points for every 1% of his health a fighter loses. carry = share of the bar he takes into the next round

  /* BEING HIT. A blow of the combo holds the other one just long enough for the next blow to reach him, so whoever lands the first one gets the whole combo. Every heavy hit knocks him down. A dash attack only pushes and staggers him. A hit while he is in the air throws him up and away.
     The last blow of the combo lifts him off his feet, and until he lands he can be hit again: see `juggle`.
     After a fall he cannot be hit until he is on his feet again and `wake` s longer, or until he attacks. lift = the fastest he still rises when he is struck in a jump. chain = spare time between two blows of a combo, hit / shot / air = how long other blows, shots and attacks from the air hold him */
  stun: { chain: 0.07, hit: 0.3, shot: 0.16, air: 0.42, lift: 120 },
  pause: 0.03,               // seconds the action freezes on every ordinary blow (the heavy ones: global.hitStop)
  buffer: 0.2,               // a button pressed this long before he is free again still counts
  align: { reach: 150, depth: 48, step: 16 },      // LINING UP: if the other one stands within reach / depth in front of him, a blow of the combo carries him up to `step` px up or down the street towards him
  down: { kb: 255, time: 0.85, wake: 0.55, pop: 260, slide: 0.0008 },            // slide = how much of his speed is left after a second of sliding on the ground, kb = a hit that pushes harder than this knocks him down. time = on the ground, pop = how high he is thrown
  combo: { step: 0.09, min: 0.4, max: 12, reset: 0.3 },            // every further hit in a row does `step` less damage, never less than `min` of it. After `max` hits he falls down whatever they were. reset = seconds of freedom after which the count starts again
  push: 1,                   // how far blows push, x the campaign's push
  /* DASH ATTACKS. Against one careful fighter a dash attack would be the answer to everything, so here it is a risk: power = x the campaign's damage, recover = x the time it takes, guard = the share of the lunge in which nothing can hit him, wait = extra seconds until he can dash again, push = how hard it shoves. It holds the other one for stun.air, a little less than its own recovery */
  dashAttack: { power: 0.6, recover: 1.45, guard: 0, wait: 0.8, push: 420 },
  /* DASH JUMP: like global.dashJump in balance.js, a little shorter. DASH JUMP ATTACK: power and recover as for the dash attacks. It lifts the other one off his feet (up, drift), so a combo can start with it or go on with it in the air (see `juggle`), and a hit is over as soon as he lands. The risk: a guard stops it, land = seconds he stands there after a miss, wait = extra seconds until he can dash again */
  dashJump: { speed: 430, from: 200, run: 1.2, drag: 260, brake: 3, slow: 170, up: 0.68, drift: 100, guard: 0.04, thrust: 470, hitSlow: 0.4 },
  leapAttack: { power: 0.5, recover: 1.1, land: 0.26, wait: 0.7, up: 430, drift: 150 },
  /* BLOCK and RECOVERY ATTACK: what differs from global.block and global.recover in balance.js. hold = how long a blocked hit keeps him behind his guard, even if he lets go of the button. Jracula's grip goes through a guard */
  block: { hold: 0.16, push: 0.7 },
  recover: { damageMult: 0.7, knockback: 230, guard: 0.72 },
  /* GRAB: what differs from global.grab in balance.js. It goes through a guard, but anything that lands first beats it. Whoever is held cannot get loose by himself: he is thrown, or the hold runs out. speed / up = how he flies when he is thrown */
  grab: { at: 0.17, open: 0.04, miss: 0.42, reach: 40, depth: 17, hold: 1.0, after: 0.5, knee: 0.36, hurl: 1.05, step: 18, speed: 1000, up: 240 },
  /* IN THE AIR: up / drift = how fast the last blow of a combo sends him up and away. Every hit in the air after that throws him up again (pop, one number per hit) and back (push, dash = by a dash attack). near = a dash after him ends this far in front of him. A heavy hit, or hit number `max`, sends him off: off = [away, up], and nothing can touch him any more until he has got up. launch = John's rising slash, spike = John's cut on the way down, which ends it */
  juggle: { up: 500, drift: 125, near: 42, max: 3, pop: [330, 280], push: 210, dash: 270, off: [400, 330], launch: 560, spike: 820 },
  fire: { time: 2.5, dps: 1.6, stack: 1, max: 3 },      // like `fire` in balance.js. max = how many stacks can burn at once
  juno: { alpha: 0.2 },      // how much can be seen of Juno in her Ultimate

  /* ---------------- FIGHTERS ----------------
     Only what differs from the campaign. Everything that is not mentioned is as in js/balance.js: speed, reach, how long a swing takes ...
     power = one dial for everything he does to the other one (1.1 = 10% more). reload = seconds for one bolt, bullet or shuriken to come back by itself (nobody drops ammo here). startPower = energy at the start of the first round */
  fighters: {
    john: {
      power: 0.791, maxHp: 168, ammo: 5, reload: 3,
      melee: { damage: 11 }, range: { damage: 9 },
      smelee: { damageMult: 0.9 }, srange: { damageMult: 1.1, energy: 30 }, special: { duration: 6, flurryCount: 3, bladeDmg: 0.45 }
    },
    jane: {
      power: 1.256, maxHp: 132, ammo: 12, reload: 1.3,
      melee: { damage: 11.5 }, range: { damage: 6, duration: 0.4, projectileSpeed: 1150 },
      smelee: { damageMult: 0.85, radius: 76, depth: 40 }, srange: { damage: 22, radius: 90 }, special: { duration: 5, damageBonus: 0, attackSpeedBonus: 1.6 }
    },
    jones: {
      power: 1.061, maxHp: 162, startPower: 50,
      melee: { damage: 10 }, range: { damage: 6 },
      smelee: { damage: 5, radius: 130, depth: 50 }, srange: { near: { damage: 20, knockback: 620 }, far: { damage: 8, knockback: 200 } },
      spells: { fireball: { damage: 24, hitDepth: 26 }, spellSword: { duration: 6, reachMult: 1.5, attackSpeedMult: 1.4, areaMult: 1.3 }, earthquake: { damagePct: 0.15 }, blizzard: { duration: 5, speedFactor: 0.6, tickPct: 0.012 }, beam: { damage: 24, depth: 16 }, nature: { duration: 8, damage: 1.5 } }
    },
    jaggy: {
      power: 0.773, maxHp: 116,
      melee: { damage: 8.5 }, command: { damageMult: 1 },
      wolf: { damageFactor: 0.22, biteEvery: 1.1 },
      smelee: { near: { damage: 18, knockback: 700, stun: 0.5 } }, srange: { damageMult: 1.7, range: 380, radius: 54, depth: 28 }, special: { duration: 6, moveMult: 1.4, attackSpeedMult: 1.2, damageMult: 1.4, regenPct: 0.004 }
    },
    jerome: {
      power: 1.452, maxHp: 135, startPower: 50,
      melee: { damage: 9 }, range: { damage: 5 }, dashAttack: { damageMult: 1.05, knockback: 300 },
      smelee: { damage: 8, heal: 0.06, radius: 130 }, srange: { damage: 7, stun: 1.1, depth: 16 }, special: { duration: 8, angels: 3, damage: 3.8 }
    },
    juno: {
      power: 0.83, maxHp: 122, ammo: 4, reload: 3, powerPerHit: 3,
      melee: { damage: 7.4 }, range: { damage: 8 }, dashAttack: { damageMult: 1.9 }, jumpMelee: { damageMult: 1.6 },
      smelee: { damage: 6 }, srange: { damage: 4, poison: { dps: 1.5 } }, blink: { damageMult: 1.5 }, special: { duration: 6, damageMult: 1.4, moveMult: 1.3 }
    },
    jragon: {
      power: 0.89, startPower: 40,
      maxHp: 156, moveSpeed: 150, knockbackMult: 0.9,
      melee: { damage: 11, duration: 0.45, hitAt: 0.42 }, range: { damage: 9, projectileSpeed: 420 }, jumpRange: { damage: 9 },
      smelee: { damageMult: 1.3, radius: 96, depth: 44 }, srange: { dps: 13, length: 230, duration: 1.8, energy: 35 }, special: { damage: 48, height: 62, band: 110 }
    },
    jracula: {
      power: 0.895, maxHp: 130, startPower: 25,
      thirst: { claw: [0.9, 1.3], attack: [1, 1.2], move: [1.1, 1.45] },
      melee: { damage: 10, hpCost: 0.006 }, range: { damage: 9.5, hp: 1.5 }, dashAttack: { damageMult: 1.3 },
      smelee: { damage: 9, radius: 96, depth: 44 }, srange: { reachAfter: 0.36, range: 230, depth: 34, dps: 18, heal: 0.5, hold: 1.1, hpCost: 0 }, special: { duration: 6, dps: 7, heal: 0.4 }
    },
    jacques: {
      power: 1.224, maxHp: 130, startPower: 25,
      melee: { damage: 9.5 }, range: { damage: 7.5, back: 760 }, dashAttack: { damageMult: 1.5 },
      smelee: { damage: 17, radius: 126, depth: 46 }, srange: { damage: 5, distance: 560, stab: { damage: 17 } }, special: { duration: 6, damage: 8, range: 200, depth: 46, every: 0.8, radius: 34, hitDepth: 22, knockback: 200 }      // (the anchor drags the other one in here as well, but the stab is a much lighter one; a guard stops the hook)
    },
    jasper: {
      power: 1.018, maxHp: 138, startPower: 25,
      melee: { damage: 9.5 },
      range: { items: { tube: { damage: 6 }, round: { damage: 9 }, scope: { damage: 13 }, beaker: { damage: 9 }, magnet: { damage: 13 }, lens: { damage: 6 } } },
      flasks: { boom: { damage: 17, radius: 76, depth: 40, knockback: 330 }, flame: { damage: 10, radius: 66, depth: 36 }, poison: { damage: 5, radius: 66, depth: 36, poison: { time: 5, dps: 1.5 } }, freeze: { damage: 5, radius: 66, depth: 36, time: 4 }, shock: { damage: 10, radius: 66, depth: 36, time: 0.6 } },
      smelee: { damage: 20, radius: 112, depth: 46 }, special: { power: 0.6, spread: 46 }
    },
    jackson: {
      power: 0.876, maxHp: 138, startPower: 25,
      melee: { damage: 10.2, duration: 0.38 }, range: { damage: 6, reach: 140 }, dashAttack: { damageMult: 1.5 },
      smelee: { damage: 4, radius: 130, depth: 48 }, srange: { damage: 4, stun: 0.5 }, special: { duration: 6, moveMult: 1.6, reach: 1.6 }
    },
    jupiter: {
      power: 1.106, maxHp: 134, startPower: 30, dash: { damage: 3, stun: 0.25 },
      melee: { damage: 11 }, range: { damage: 15, stun: 0.35 }, dashAttack: { damageMult: 1.2 },
      smelee: { damage: 30, radius: 108, depth: 42 }, srange: { damage: 20, stun: 0.9, depth: 16 }, special: { damage: 17, time: 4, gap: 0.2, warn: 0.42, radius: 54, depth: 24, knockback: 300 }
    }
  },

  /* ---------------- THE COMPUTER'S FIGHTER (js/bot.js) ----------------
     react = seconds until it notices something, dodge = how often it gets out of the way of what it has noticed, block = how often it blocks instead, rise = how often it gets up with a recovery attack, combo = how often it follows a blow that landed with the next one, aggr = how keen it is to come close, think = seconds between two decisions, aim = how carefully it lines up, slip = chance that it just stands there for a moment */
  bot: {
    easy:   { name: 'Easy',   desc: 'Slow to react and leaves openings.', react: 0.5, dodge: 0.15, block: 0.2, rise: 0.25, combo: 0.45, aggr: 0.4, think: 0.5, aim: 0.35, slip: 0.35, grab: 0.15 },
    normal: { name: 'Normal', desc: 'A fair fight.', react: 0.34, dodge: 0.42, block: 0.45, rise: 0.5, combo: 0.75, aggr: 0.65, think: 0.32, aim: 0.7, slip: 0.12, grab: 0.4 },
    hard:   { name: 'Hard',   desc: 'Dodges, punishes mistakes and finishes its combos.', react: 0.22, dodge: 0.72, block: 0.7, rise: 0.75, combo: 0.95, aggr: 0.85, think: 0.2, aim: 0.95, slip: 0.02, grab: 0.65 }
  }
};
for (const k of ['block', 'recover', 'grab']) B.versus[k] = Object.assign({}, B.global[k], B.versus[k]);
// the finished numbers of a fighter: the campaign's, with the ones above laid over them
const isObj = v => !!v && typeof v === 'object' && !Array.isArray(v), copy = v => isObj(v) ? Object.fromEntries(Object.entries(v).map(([k, q]) => [k, copy(q)])) : Array.isArray(v) ? v.map(copy) : v;
const lay = (a, b) => { for (const k in b) a[k] = isObj(b[k]) && isObj(a[k]) ? lay(a[k], b[k]) : copy(b[k]); return a; };
B.versus.of = id => { const c = lay(copy(B.players[id]), B.versus.fighters[id] || {}); c.wolf = Object.assign({}, B.dogs, c.wolf); const d = c.dashAttack, r = B.versus.dashAttack; d.damageMult *= r.power; d.duration *= r.recover; d.guard = r.guard; delete d.stun; const l = c.leapAttack, q = B.versus.leapAttack; l.damageMult *= q.power; l.duration *= q.recover; if (l.stun) l.stun = 0; return c; };
})();
