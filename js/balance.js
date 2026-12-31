/* =====================================================================
   FIGHTERS VS FRIGHTERS - BALANCE FILE
   Every number that affects difficulty lives here. Edit, save, refresh.
   Times are in seconds, speeds in pixels/second, "dmg" is raw health points.
   ===================================================================== */
window.BALANCE = {

  /* ---------------- GLOBAL RULES ---------------- */
  global: {
    powerPerHit: 4,            // energy gained per successful melee / ranged hit (the Ultimate needs 100). A fighter can have a powerPerHit of his own. Attacks that are paid for with energy earn none: every Special attack, Jones' bolts, Jragon's fireballs. Neither does Jerome's holy bolt, which costs nothing
    energyRegen: 2,            // energy that comes back every second by itself, for everybody. A fighter can have an energyRegen of his own
    hurtIframes: 0.5,          // invulnerability after taking any hit
    hurtKnockback: { px: 28 }, // how far a hit pushes the player away from the attacker (a character can have knockbackMult)
    hitStop: { scale: 1, gap: 0.16, heavy: 0.045, finisher: 0.08, blast: 0.05, hurt: 0.05, bossDeath: 0.3 },   // seconds the action freezes on a hard hit. gap = shortest time between two freezes, scale 0 = off
    minionDmg: 0.92,           // everything an ordinary enemy does to a player, times this (bosses are not affected). Lower than 1 because minions have more health than they used to
    enemySwingDamage: 1.0,     // one dial for every enemy swing (1.3 = 30% harder)
    groundReach: 88,           // melee swings from the ground reach this high (px): flyers above it need a jump attack
    flyers: { height: [96, 120], windup: 0.45, diveTime: 0.55, diveTo: 16, overshoot: 150, firstDive: [1.2, 3.4], nextDive: [1.6, 3.6], batStay: 11 },   // bats and imps: each keeps its own height within `height`, hangs still for `windup`, then swoops down to diveTo and out the other side
    knockdownThreshold: 0.20,  // taking more than this fraction of max health ...
    knockdownWindow: 1.0,      // ... within this many seconds knocks the player down
    knockdownTime: 1.0,        // seconds on the ground (invulnerable) before getting back up
    dash: { dist: 120, up: 78, time: 0.15, cooldown: 1, doubleTap: 0.28, grace: 0.16 },   // DASH: the dash button, or tap left or right twice (or up / down: `up` = how far across the street, which is 156 deep) within `doubleTap` s, ready again after `cooldown` s. dist = about 3 character widths. Nothing can hit the fighter while he is dashing. Melee during the dash, or within `grace` s after it = DASH ATTACK (dashAttack of each fighter, below)
    /* DASH JUMP: jump during a dash (or within dash.grace s after it) = a long, low leap. speed = how fast he takes off (px/s), and un more for every px/s he runs faster than rom (the horse, the werewolf, boots), drag = how much of that he loses per second (x brake if the stick is held against it), never below slow. up = strength of the jump, x jumpVelocity (0.7 = half as high). drift = how fast he goes on up or down the street after a dash that way. guard = the most that is left of the dash's protection.
       Melee in the air after that = DASH JUMP ATTACK (leapAttack of each fighter, below): thrust = how fast he is at least from then on, hitSlow = share of his speed once it has hit somebody */
    dashJump: { speed: 470, from: 200, run: 1.9, drag: 240, brake: 3, slow: 200, up: 0.7, drift: 110, guard: 0.12, thrust: 520, hitSlow: 0.45 },
    bossSupplies: { every: 16, heart: 0.3 },      // every stage but the last: during a boss fight there are no other enemies to drop anything, so every `every` seconds an ammo drop (or, with this chance, a heart) appears
    airAttackMove: 0.4,        // movement speed multiplier during a JUMP attack. Attacks on the ground root the fighter to the spot (Jane's machine gun is the one exception: special.moveFactor)
    showDamageNumbers: true,
    maxBats: 10,               // cap on bats summoned by the Vampire boss
    gravity: 1500,             // jump gravity. Jump height = jumpVelocity^2 / (2 x gravity): the v9.1 values (608 / 622 / 566) are the old ones x1.414, i.e. double the height (about 123 px for John)
    /* BLOCK (hold the button). He stands still behind his guard and can still turn round. reduce = share of the damage from the front that never reaches him, knockdown = how much more it takes to knock him down, push = how far he is pushed back, x the normal push. From behind everything counts in full.
       Grabs, bites at the throat and the slams that floor everybody bounce off it too, if they come from the front. While he blocks, the melee button is his SPECIAL MELEE ATTACK and the ranged button his SPECIAL RANGED ATTACK (`smelee` and `srange` of each fighter, below). Both are paid for with energy */
    block: { reduce: 0.8, knockdown: 3, push: 0.35 },
    /* GETTING IN EACH OTHER'S WAY. Two bodies touch when they are closer than x times both their widths, and z px across the street. hold = seconds of pushing after which a fighter slips past, pass = how long he is then let through (and until he is clear), push = how fast (px per second) enemies that stand inside each other drift apart */
    body: { x: 0.3, z: 11, hold: 0.35, pass: 0.45, push: 150 },
    /* RECOVERY ATTACK: melee while he lies on the ground, from `after` s on. He gets up in a crouch and strikes to the front, then behind him. hits = when each blow lands (share of duration), guard = the share of it in which nothing can hit him, damageMult x melee damage */
    recover: { after: 0.3, duration: 0.6, hits: [0.28, 0.77], guard: 0.8, damageMult: 1, depth: 32, knockback: 270, stun: 0.35 },
    /* HIT INTO THE AIR (John's rising slash): gravity while they are up there, spike = how fast a blow from above sends them back down, lie = seconds on the ground afterwards */
    /* GRAB: left or right while blocking, or melee and ranged pressed together (`together` = how many seconds apart the two may be). at = seconds until the hand is there, step = how far he steps in, open = how long it can still catch somebody, miss = how long he stands there with nothing in his hand
       reach / depth = how near they have to be. hold = seconds until they tear themselves loose, after = at least this long again after a knee. hits = knees, knee / hurl / crash = damage of a knee, of being thrown, of being hit by somebody who is thrown (x his melee damage)
       lean = a direction that was already held throws after this long. speed / up / side = how he flies, wide = depth of what he knocks over, off = how far both are pushed when somebody gets loose. Bosses, everything that flies and whatever has noGrab cannot be grabbed */
    grab: { together: 0.075, at: 0.12, step: 14, open: 0.05, miss: 0.3, reach: 44, depth: 20, hold: 1.5, after: 0.7, hits: 3, hitTime: 0.27, hitAt: 0.13, knee: 0.55, hurl: 1.3, crash: 1, lean: 0.32, throwTime: 0.42, speed: 600, up: 290, side: 150, wide: 28, off: 150 },
    juggle: { gravity: 1150, spike: 760, lie: 0.5 },
    chain: {   // 3-HIT MELEE CHAIN (grounded only): tap melee again within `window` s of a swing finishing to follow up. The 3rd hit is the heavy finisher; after it the chain starts over.
      window: 0.45, buffer: 0.28,   // window = how long after a swing you have to start the next one; buffer = a tap during a swing is remembered this long
      hits: [   // dur = swing time multiplier, dmg / reach / depth / kb = multipliers on the fighter's own melee numbers, hitAt = when in the swing it lands, step = px the fighter steps forward by himself during the wind-up
        { dur: 1,    dmg: 1, reach: 1.15, depth: 1,    kb: 1,   step: 16 },
        { dur: 0.95, dmg: 1, reach: 1.25, depth: 1,    kb: 1,   hitAt: 0.58, step: 16 },
        { dur: 1.55, dmg: 2, reach: 1.55, depth: 1.25, kb: 2.4, hitAt: 0.52, step: 26 }
      ] },

    zChaseDelay: [0, 4],       // every enemy waits a random time in this range (seconds after spawning) before it starts matching the player's depth (Z), so crowds spread out. [0, 0] = the old behaviour
    test: { zombieHp: 100, maxZombies: 6, interval: 1.2 },   // PRACTICE MODE: the zombies it summons (hit points, how many can be alive, seconds between spawns)

    /* LOCAL MULTIPLAYER (two players): multipliers on top of the stage and the difficulty. enemyHp / bossHp = health of ordinary enemies and bosses, enemyDmg = their damage, enemies = how many come in a wave, spawnInterval = seconds between them (lower = faster),
       supplies = time between the ammo drops and hearts of a boss fight, reviveHp = the share of his health a fallen player gets back with when his partner revives him after a wave */
    coop: { enemyHp: 1.5, bossHp: 2.2, enemyDmg: 1, enemies: 1.5, spawnInterval: 0.67, supplies: 1, reviveHp: 0.5 },

    drops: { heartChance: 0.10, heartHeal: 0.10, ammoChance: 0.20, manaGain: 10, lifetime: 15 }   // every killed minion rolls each chance; hearts heal a fraction of max health. The second roll suits whoever made the kill (`ammoDrop` in his block): ammo for John, Jane and Juno, an energy crystal (+manaGain energy) for Jones, Jerome, Jragon, Jracula, Jacques and Jupiter, another heart for Jaggy
  },

  /* ---------------- THE CAMPAIGN (v67) ----------------
     Five stages. The first is always `first`; after it the map offers `choices` of the middle stages (everything that is neither `first` nor in `last`), never one that has been offered before; the fifth is one of `last` (the upper road, the lower road).
     hp = x the health of every Frighter and boss in the campaign, on every difficulty (not in Practice mode and Versus mode).
     How hard a stage is depends on WHEN it is played: `levels` has one entry for each of the five. minionHp / bossHp = health, dmgMult = damage, crowd = enemies in each of the three waves.
     `tune` in a stage evens the places out: its enemies hit harder or softer by nature, and at the same level every stage should be equally hard */
  campaign: { hp: 1.35, first: ['grave', 'forest'], last: ['heaven', 'hell'], choices: 2, levels: [
    { minionHp: 35, bossHp: 1313, dmgMult: 1, crowd: [36, 40, 42] },
    { minionHp: 52, bossHp: 2000, dmgMult: 0.95, crowd: [32, 36, 38] },
    { minionHp: 74, bossHp: 2850, dmgMult: 1.13, crowd: [30, 34, 36] },
    { minionHp: 100, bossHp: 4000, dmgMult: 1.36, crowd: [28, 32, 34] },
    { minionHp: 132, bossHp: 5300, dmgMult: 1.42, crowd: [24, 28, 30] }
  ],
    /* CHANCE ENCOUNTERS, one on the road before every stage but the first (MEETS in js/game.js). odds = how likely each is against the others (never the same twice running; the challenger once in a campaign at most).
       challenger: who = the fighters he can be, in their Variant look (first of all those who have not joined yet, see `unlocks`). hp / dmg = how much stronger than in Versus, before the 2nd, 3rd, 4th and 5th stage. coopHp = x his health against two. level = how well he plays (versus.bot)
       boons = what the old man gives for one stage: hp / energy a second, or a share of damage. potion = share of the health that is won or lost for good */
    meets: {
      odds: { challenger: 1, monster: 1, horde: 1, stranger: 1, camp: 1, calm: 2, dealer: 1, stray: 1, stone: 1, angel: 1.2 },      // (the challenger is not drawn like the others: he comes exactly once in every campaign. The angel only after the 3rd or 4th stage)
      stone: { cost: 0.25 },      // the Philosopher's Stone: this share of the greatest health is gone for the rest of the campaign
      challenger: { who: ['jones', 'jaggy', 'jracula', 'jasper', 'jackson', 'juno', 'jacques', 'jragon', 'jerome'], hp: [1.2, 1.5, 1.9, 2.5], dmg: [0.95, 1.05, 1.15, 1.3], coopHp: 2.3, level: { easy: 'easy', normal: 'normal', hard: 'hard' } },
      // the monsters and the perk each of them gives. hp = their health against the boss of a stage
      monster: { who: { gargoyle: 'stoneform', reaperBoss: 'deathtouch', murderer: 'frenzy', lurker: 'lurkfeet' }, hp: 0.72 },
      boons: { hp: { amount: 0.5, col: '96,220,110', text: '+0.5 health a second' }, energy: { amount: 1, col: '70,210,200', text: '+1 energy a second' }, dmg: { amount: 0.1, col: '255,150,50', text: '+10% damage' } },
      potion: { good: 0.2, bad: 0.1 }
    }
  },

  /* ---------------- UNLOCKING (js/save.js) ----------------
     start = who is there from the beginning. Everybody else joins once he has been beaten as the Mysterious Challenger, on any difficulty; he is always somebody who has not joined yet. `last` is never met there: he comes when all the others have won the campaign, on one of `lastOn`.
     skinOn = win the campaign with a fighter on this difficulty, and his Variant look is his.
     perks = the perks of his own (1 = perks.unique, 2 = unique2, 3 = unique3): winning on one of perkOn with him, the fifth stage being Fallen Heaven or Demon's Inferno, unlocks the one named there. The one that is not named is his from the start. devRuns = do runs in Developer mode (cheat code DEV) count? */
  unlocks: { on: true, start: ['john', 'jane'], last: 'jupiter', lastOn: ['normal', 'hard'], skinOn: 'hard', devRuns: false, perkOn: ['normal', 'hard'], perks: {
    john:    { heaven: 2, hell: 1 }, jane:    { heaven: 3, hell: 1 }, jones:   { heaven: 2, hell: 3 }, jaggy:   { heaven: 2, hell: 3 },
    jerome:  { heaven: 3, hell: 2 }, juno:    { heaven: 2, hell: 3 }, jragon:  { heaven: 1, hell: 3 }, jracula: { heaven: 1, hell: 2 },
    jacques: { heaven: 1, hell: 2 }, jasper:  { heaven: 2, hell: 3 }, jackson: { heaven: 2, hell: 1 }, jupiter: { heaven: 3, hell: 2 } } },

  /* ---------------- DIFFICULTY (chosen on the fighter screen) ----------------
     multipliers on top of every stage: enemyDmg, enemyHp, bossHp, spawnInterval (lower = faster), windup (warning time before an attack; lower = less time to react), hearts (chance of a heart drop) */
  difficulty: {
    easy:   { name: 'Easy',   desc: 'Weaker Frighters, longer warnings, more hearts.', enemyDmg: 0.6, enemyHp: 0.85, bossHp: 0.8,  spawnInterval: 1.15, windup: 1.25, hearts: 1.5 },
    normal: { name: 'Normal', desc: 'Standard Frighters and damage.',                  enemyDmg: 1.23, enemyHp: 1,  bossHp: 1.15, spawnInterval: 1,    windup: 1,    hearts: 1 },
    hard:   { name: 'Hard',   desc: 'Tougher, faster Frighters that hit harder. Fewer hearts.', enemyDmg: 1.6, enemyHp: 1.2, bossHp: 1.3,  spawnInterval: 0.88, windup: 0.8, hearts: 0.6 }
  },

  /* ON FIRE: whoever is hit by Jragon's fire (his last axe blow, his fireballs, his flamethrower, the lava wave) or by Jones' fireball burns for `time` s and loses `dps` health per second (x the damage bonus).
     Every further hit adds another stack with its own time, and what they do adds up: three stacks = 3 x dps. The more somebody burns, the longer it lasts: a new stack burns `stack` s longer for every stack that is already alight (none yet: 3 s, one: 4 s, two: 5 s ...). He can still do everything while he burns */
  fire: { time: 3, dps: 5, stack: 1 },

  /* background scroll speed relative to the camera (1 = moves with the floor). far = sky and distance, mid = nearer scenery */
  parallax: { far: 0.12, back: 0.26, mid: 0.5 },
  /* animated backgrounds (js/bgfx.js): twinkling stars, swaying trees, mist, fireflies, blowing sand, embers ... set animated to false to switch it all off */
  background: { animated: true },

  /* ---------------- PLAYER CHARACTERS ---------------- */
  players: {
    john: {
      name: 'John', maxHp: 174, moveSpeed: 150, airMove: 1, jumpVelocity: 608, ammo: 10, ammoBag: 5, specialWait: 0.5,        // specialWait = seconds after a Special attack is over until he can begin another one (both share it). ammo = crossbow bolts per stage, ammoBag = how many an ammo bag gives back
      melee:   { damage: 20, duration: 0.42, hitAt: 0.45, reach: 64, depth: 26, reachMult: 1.1 },     // reachMult = how far every blow of the sword reaches, x what is measured on the model. duration = whole swing; hitAt = fraction when the hit lands
      range:   { damage: 10, duration: 0.62, fireAt: 0.5, projectileSpeed: 620, gravity: 107 },  // the bolt arcs downward (gravity) and lands after about 635 px
      finisher: { depthMult: 1.9, flat: true },                                       // 3rd hit of the chain: a flat two-handed slash. It reaches further in depth, but only at the height the blade sweeps
      special: { duration: 10, flurryCount: 5, flurrySpacing: 46, flurryDelay: 0.07 }  // sword flurry: every melee swing, rising slash (45 degrees up) and dash attack (straight ahead) sends out 5 flying blades, each as strong as the blow that threw it
    },
    jane: {
      name: 'Jane', maxHp: 168, moveSpeed: 150, jumpVelocity: 608, ammo: 50, ammoBag: 10, specialWait: 0.5,        // ammo = bullets per stage, ammoBag = how many an ammo bag gives back (unlimited during Machine gun)
      melee:   { damage: 20, duration: 0.40, hitAt: 0.45, reach: 56, depth: 26 },
      range:   { damage: 19, duration: 0.26, fireAt: 0.3, projectileSpeed: 900, gravity: 0 },    // bullets fly straight
      special: { duration: 10, attackSpeedBonus: 2.0, damageBonus: 1.0, moveFactor: 0.65 }              // machine gun: +200% attack speed, +100% damage, unlimited ammo; she can walk while firing at moveFactor x her speed
    },
    jones: {
      name: 'Jones', maxHp: 170, moveSpeed: 150, jumpVelocity: 608, ammo: 0, ammoDrop: 'mana',        // Jones never needs ammunition. ENERGY is the Energy bar, in points: a bolt costs some (range.energy), his Special attacks (smelee, srange), a spell 50 (spells.cost)
      melee:   { damage: 20, duration: 0.40, hitAt: 0.45, reach: 56, depth: 26 },       // staff strike (same damage as Jane)
      range:   { damage: 8, duration: 0.40, fireAt: 0.35, projectileSpeed: 560, gravity: 0, maxDistance: 480, energy: 5 },   // energy bolt: straight, fades out after maxDistance (about half the 960px screen)
      special: { duration: 10 },
      /* CASTING: hold the Ultimate button and he raises his staff; left or right = Fireball that way, up = Blizzard, down = Earthquake, the melee button = Spell sword, the ranged button = Arcane laser, Block = Nature shield. Letting go casts nothing. */
      spells: {
        cost: 50,                                                                       // energy for each spell
        fireball:   { damage: 50, speed: 430, hitWidth: 44, hitDepth: 44 },             // large fireball that passes through every enemy and sets each on fire
        spellSword: { duration: 10, damageMult: 1, reachMult: 2, areaMult: 2, attackSpeedMult: 2 },   // staff becomes a sword: normal melee damage, x2 reach, x2 depth (area), double swing speed
        earthquake: { damagePct: 0.375, bossDamagePct: 0.10, knockback: 520, bossKnockbackFactor: 0.5 },   // % of each enemy's MAX health; every enemy on screen is knocked back
        blizzard:   { duration: 8, speedFactor: 0.5, tickPct: 0.025, bossTickPct: 0.01 },   // all enemy movement speed x0.5 for the duration, and every second each enemy loses tickPct of its MAX health (bosses bossTickPct)
        beam:       { damage: 75, knockback: 160, duration: 0.8, hitAt: 0.32, time: 0.42, depth: 20, height: 44 },      // the ARCANE LASER: hits everybody in its line at once, right to the edge of the screen. Nothing but damage
        nature:     { duration: 10, reduce: 0.25, damage: 8, tick: 0.5, radius: 66, depth: 26 }      // NATURE SHIELD: `reduce` less damage from everything for `duration` s, and the leaves do `damage` every `tick` s to whoever is within radius / depth
      }
    },
    /* JAGGY: melee-only, fastest runner, starts with a wolf. Ranged button = COMMAND (no ammo). His second drop is another heart. */
    jaggy: {
      name: 'Jaggy', maxHp: 89, moveSpeed: 195, jumpVelocity: 622, ammo: 0, ammoDrop: 'heart', startDogs: 1,
      melee:   { damage: 12, duration: 0.28, hitAt: 0.5, reach: 62, depth: 26 },      // fast, high-damage claw rake
      range:   { duration: 0.45, fireAt: 0.4 },                                      // the Command call animation (no projectile)
      command: { cooldown: 0.5, leapSpeed: 950, damageMult: 1.0, timeout: 1.5, wwCooldownMult: 0.5 },   // the enemy closest to Jaggy among those in front of him, or behind him if there is nobody in front, is attacked by the ONE wolf that is nearest to it: it leaps, bites it once (damageMult x a normal dog bite), then goes on fighting by itself. timeout = give up if it hasn't arrived. wwCooldownMult = cooldown multiplier while in werewolf mode
      special: { duration: 10, hpBonus: 0.15, lunge: 60, moveMult: 1.95, jumpMult: 1.2, attackSpeedMult: 1.35, damageMult: 2.3, regenPct: 0.003 }   // WEREWOLF: +15% max HP (kept as extra current HP), faster, 2.3x claw damage, and regenPct of max health regained every second
    },
    /* JEROME: exorcist. He has no ammunition. His holy bolt is weak and costs only a little energy; the Holy Beam and the chant are his Special attacks. Both the bolt and the beam MARK whoever they hit: a marked Frighter that he kills with the book heals him. Ammo drops are energy crystals (+manaGain), as for Jones. */
    jerome: {
      name: 'Jerome', maxHp: 148, moveSpeed: 150, jumpVelocity: 608, ammo: 0, ammoDrop: 'mana',
      melee:   { damage: 17, duration: 0.40, hitAt: 0.45, reach: 56, depth: 26 },                                     // the holy book, swung
      range:   { damage: 9, duration: 0.46, fireAt: 0.5, projectileSpeed: 540, maxDistance: 480, energy: 5 },
      mark:    { time: 8, heal: 0.04 },                                                                                 // how long a mark stays, and the share of his max health he gets for killing a marked Frighter with the book
      // the bolt: a bolt of holy light out of the book: straight, fades out after maxDistance (half the screen)
      special: { duration: 10, angels: 5, damage: 10.5, attackEvery: 1.4, speed: 250, reach: 66, depth: 26 }            // HOLY ARMY: angels come down and fight on their own; each picks another target. damage (x his damage bonus) per blow. He keeps gaining energy while they are here
    },
    /* JUNO: kunoichi. The fastest hands in the game and very little health. She has her own 6-hit chain and a double jump from the start.
       Her Special melee attack throws the KUNAI: it hits everyone it passes, comes down after about half a screen and stays there. While it is gone she cannot cut, but pressing melee (also in the air) takes her straight to it with a spinning slash; walking over it picks it up. */
    juno: {
      name: 'Juno', maxHp: 109, moveSpeed: 180, jumpVelocity: 622, ammo: 5, ammoBag: 5, doubleJump: 0.95, powerPerHit: 2,      // ammo = shuriken. doubleJump = strength of the second jump. powerPerHit replaces global.powerPerHit: she lands twice as many blows as the others
      melee:   { damage: 14, duration: 0.21, hitAt: 0.44, reach: 56, depth: 26 },
      chain: { window: 0.45, buffer: 0.28, hits: [      // like global.chain, but six quick cuts: down, backhand, lunging stab, full turn in the air, rising cut into a backflip, somersault finisher. x1 = the least distance a cut reaches in front of her
        { dur: 1,    dmg: 1,   reach: 1, depth: 1,    kb: 0.7, step: 14 },
        { dur: 1,    dmg: 1,   reach: 1, depth: 1,    kb: 0.7, step: 14, x1: 70 },
        { dur: 1,    dmg: 1,   reach: 1, depth: 1,    kb: 0.7, step: 20 },
        { dur: 1.1,  dmg: 1.2, reach: 1, depth: 1.35, kb: 0.8, step: 12, x1: 72 },
        { dur: 1.35, dmg: 1.4, reach: 1, depth: 1,    kb: 0.8, hitAt: 0.36, step: 10 },
        { dur: 2.15, dmg: 3.2, reach: 1, depth: 1.3, kb: 2.4, hitAt: 0.6, step: 30 }
      ] },
      range:   { damage: 20, duration: 0.36, fireAt: 0.35, projectileSpeed: 760, maxDistance: 680 },      // shuriken: falls in an arc from the moment it is thrown and lands after maxDistance (3/4 of the screen, counted from her)
      special: { duration: 10, damageMult: 1.5, moveMult: 1.5, alpha: 0.52, vanishAt: 0.72 }                                              // VANISH: ordinary enemies lose sight of her and stop attacking; bosses still see her. damageMult = everything she deals while it lasts, moveMult = how much faster she walks
    },
    /* JRAGON: slow, heavy demon with an axe and lots of health. No ammo. Ranged = a slow, hard-hitting fireball. Ultimate = axe slam, and a wave of lava rolls over the whole stage. All his fire sets enemies alight (see `fire`), and so does the last blow of his combo. */
    jragon: {
      name: 'Jragon', knockbackMult: 0.55, maxHp: 196, moveSpeed: 135, jumpVelocity: 575, ammo: 0, ammoDrop: 'mana', shadow: 24,
      melee:   { damage: 22, duration: 0.5, hitAt: 0.5, reach: 101, depth: 32 },                                            // heavy axe swing (the 3-hit chain multipliers in global.chain apply on top)
      range:   { damage: 16.8, duration: 0.62, fireAt: 0.5, projectileSpeed: 300, gravity: 0, splash: 46, energy: 10 },                     // slow fireball that explodes on the first enemy it touches (radius = splash). Costs energy
      special: { damage: 90, wait: 0.25, speed: 640, height: 150, bossMaxPct: 0.18, stun: 0.6 }                          // LAVA WAVE: starts `wait` s after the axe has landed, comes in from the side behind him at `speed` px/s and hits everybody lower than `height` once. A boss loses at most bossMaxPct of its max health
    },
    /* JRACULA: vampire. He pays for his attacks with his own BLOOD, and the less of it he has left the more dangerous he gets.
       thirst = what he is like at [full health, 1 health]; in between it changes evenly with the health he has lost. claw = x melee damage, attack = x melee speed, move = x moveSpeed.
       His own attacks can never kill him: hpCost is a share of the health he has LEFT above 1 point, so every swing costs a little less than the one before and at 1 health it is free. `hp` is a fixed price in health points. */
    jracula: {
      name: 'Jracula', maxHp: 135, moveSpeed: 118, jumpVelocity: 608, ammo: 0, ammoDrop: 'mana',
      thirst:  { claw: [0.85, 1.8], attack: [1, 1.6], move: [1, 1.85], full: 0.99 },      // (the second numbers are replaced at the end of this file: at `full` thirst he is exactly as strong and as fast as Jaggy's werewolf)
      melee:   { damage: 20, duration: 0.38, hitAt: 0.45, reach: 62, depth: 28, hpCost: 0.016 },                             // claws, struck forward
      chain: { window: 0.45, buffer: 0.28, hits: [
        { dur: 1,   dmg: 1,   reach: 1, depth: 1,    kb: 1,   step: 22 },
        { dur: 1,   dmg: 1,   reach: 1, depth: 1,    kb: 1,   step: 20, x1: 62 },
        { dur: 1.5, dmg: 2,   reach: 1, depth: 1.25, kb: 2.4, hitAt: 0.5, step: 30, x1: 70 }
      ] },
      range:   { damage: 31, duration: 0.5, fireAt: 0.5, projectileSpeed: 520, hp: 3 },                                      // a bat flies out of his coat, straight on, and bites the first enemy it meets. Always the same damage, whatever his health
      special: { duration: 10, dps: 8, tick: 0.5, heal: 0.12, speed: 470 }                                                  // SWARM: one bat for every enemy on the screen, bosses too. It hangs on for `duration` s (or until its victim dies), takes dps (x his damage bonus) per second and sends `heal` of that back to him as health
    },
    /* JACQUES: an old sea captain with a rapier and, on his back, an anchor on a rope. Quick hands, slow feet. His combo has four blows, most of them thrusts.
       THE ANCHOR (range, smelee, srange): while it is out he has nothing to throw. If somebody hits him or knocks him down while it is out there, it comes straight back to him from wherever it is. */
    jacques: {
      name: 'Jacques', maxHp: 148, moveSpeed: 136, jumpVelocity: 604, ammo: 0, ammoDrop: 'mana',
      melee:   { damage: 15, duration: 0.3, hitAt: 0.4, reach: 72, depth: 24 },
      chain: { window: 0.45, buffer: 0.28, hits: [      // thrust, thrust, a flat cut, and a lunge
        { dur: 1,    dmg: 1,   reach: 1, depth: 1,    kb: 0.8, step: 14 },
        { dur: 1,    dmg: 1,   reach: 1, depth: 1,    kb: 0.8, step: 14 },
        { dur: 1.1,  dmg: 1.1, reach: 1, depth: 1.5,  kb: 0.8, step: 14 },
        { dur: 1.7,  dmg: 2.4, reach: 1, depth: 1.15, kb: 2.4, hitAt: 0.42, step: 34 }
      ] },
      range:   { damage: 15, fireAt: 0.4, projectileSpeed: 800, distance: 480, hang: 0.16, back: 900, home: 1500, width: 26, depth: 19 },      // ANCHOR THROW: `fireAt` s of wind-up, flies `distance` px (half the screen) and falls all the way, lies there for `hang` s, and is hauled back in at `back` px/s. Hurts whoever it meets on the way out and once more on the way back. home = how fast it returns if he is hit
      special: { duration: 10, shake: 0.5, damage: 28, range: 216, depth: 84, every: 0.64, radius: 38, hitDepth: 26, knockback: 180, stun: 0.25 }      // CURSED ANCHOR: he shakes for `shake` s, then the anchor comes loose and floats behind him on its rope. Whoever is in front of him within `range` px (three times the reach of his rapier) and `depth` px up or down the street gets it in the chest, once every `every` s, and so does everybody within radius / hitDepth of him. With Another Anchor there are more of them. No anchor throw, swing or hook meanwhile
    },
    /* JASPER: a mad scientist. His clipboard is a poor weapon, and what he throws is anybody's guess: every ranged attack is one of `items`, every flask one of `flasks` (chosen at random).
       items: distance = how far it flies before it reaches the ground, speed = px/s. flasks: what happens where one breaks, to everybody within radius / depth. time = how long it goes on afterwards. The poison is Juno's, except that it is Jasper's own damage it adds to */
    jasper: {
      name: 'Jasper', maxHp: 130, moveSpeed: 152, jumpVelocity: 608, ammo: 0, ammoDrop: 'mana',
      melee:   { damage: 12, duration: 0.36, hitAt: 0.44, reach: 60, depth: 26 },
      range:   { duration: 0.42, fireAt: 0.44, energy: 5, items: {
        tube:   { damage: 16, speed: 780, distance: 640 },
        round:  { damage: 25, speed: 560, distance: 430 },
        scope:  { damage: 38, speed: 540, distance: 270 },
        beaker: { damage: 25, speed: 560, distance: 430 },
        magnet: { damage: 38, speed: 560, distance: 430 },
        lens:   { damage: 16, speed: 780, distance: 640 } } },
      flasks: {
        boom:   { damage: 44, radius: 108, depth: 62, knockback: 430 },
        flame:  { damage: 26, radius: 96, depth: 56, knockback: 90, time: 3 },                                       // sets them on fire (global.fire) for `time` s
        poison: { damage: 10, radius: 96, depth: 56, knockback: 60, poison: { time: 10, dps: 5, slow: 0.25, weak: 0.25 } },
        freeze: { damage: 10, radius: 96, depth: 56, knockback: 60, time: 10, slow: 0.5 },                           // slow = what is left of their speed
        shock:  { damage: 26, radius: 96, depth: 56, knockback: 60, time: 1 }                                        // paralysed for `time` s. Not bosses
      },
      special: { time: 3, gap: 0.2, power: 0.8, up: 0.42, down: 0.34, flight: 0.95, gravity: 1150, spread: 16 }      // THE OLD BOX: he digs in it for `time` s and throws a flask out over his head every `gap` s, each at another enemy. power = x the damage of his flasks. up / down = seconds to bring the box out and to put it away, flight = how long a flask is in the air, spread = how far beside the target it may come down
    },
    /* JACKSON: a farmer with a hoe and a rope. Both are combos, and he can go from one to the other in the middle: a blow of the hoe followed by the lasso goes on with the lasso's next blow, and the other way round.
       whip = the lasso as a weapon (3 blows, no energy): less damage than the hoe, but it reaches much further. On horseback every lasso attack reaches `special.reach` times as far and his Special attacks are free */
    jackson: {
      name: 'Jackson', maxHp: 150, moveSpeed: 150, jumpVelocity: 606, ammo: 0, ammoDrop: 'mana',
      melee:   { damage: 17.5, duration: 0.33, hitAt: 0.45, reach: 80, depth: 26 },
      chain: { window: 0.5, buffer: 0.32, hits: [      // down, across, up, and down into the ground
        { dur: 1,    dmg: 1,   reach: 1, depth: 1,    kb: 0.7, step: 16 },
        { dur: 1,    dmg: 1,   reach: 1, depth: 1.25, kb: 0.7, step: 16 },
        { dur: 1.05, dmg: 1.1, reach: 1, depth: 1,    kb: 0.7, step: 16 },
        { dur: 1.7,  dmg: 2.3, reach: 1, depth: 1.25, kb: 2.3, hitAt: 0.52, step: 26 }
      ] },
      range:   { damage: 12, duration: 0.36, fireAt: 0.46, reach: 160, depth: 20, hits: [ { dur: 1, dmg: 1, kb: 0.6 }, { dur: 1, dmg: 1, kb: 0.6 }, { dur: 1.55, dmg: 1.9, kb: 1.9, fireAt: 0.56, reach: 1.12 } ] },
      special: { duration: 10, moveMult: 2, reach: 2 }                                                               // HIS HORSE
    },
    /* JUPITER: the God Emperor before he fell. Strong on purpose: he has to be earned with everybody else. Everything he does is lightning, and whoever is struck by it is paralysed for a moment (`stun`). Bosses only by the beam.
       dash = every dash of his does a little damage and paralyses, without the Thunder Dashers perk */
    jupiter: {
      name: 'Jupiter', maxHp: 140, moveSpeed: 140, jumpVelocity: 600, ammo: 0, ammoDrop: 'mana', shadow: 24,
      dash:    { damage: 10, stun: 0.5, width: 34 },
      melee:   { damage: 22.5, duration: 0.42, hitAt: 0.42, reach: 72, depth: 28 },
      chain: { window: 0.45, buffer: 0.28, hits: [
        { dur: 1,    dmg: 1, reach: 1, depth: 1,    kb: 1,   step: 18 },
        { dur: 1,    dmg: 1, reach: 1, depth: 1,    kb: 1,   step: 18 },
        { dur: 1.45, dmg: 2, reach: 1, depth: 1.35, kb: 1.6, hitAt: 0.45, step: 24, stun: 0.5 }
      ] },
      range:   { damage: 37, duration: 0.5, fireAt: 0.5, projectileSpeed: 780, energy: 10, stun: 0.5, radius: 105, depth: 58 },      // LIGHTNING BOLT: straight on, strikes the first enemy it meets; whoever stands within radius / depth of it is paralysed too, but takes no damage
      special: { damage: 31, time: 5, gap: 0.17, warn: 0.22, radius: 66, depth: 30, knockback: 420 }      // WRATH: both fists on the ground, and for `time` s a bolt of lightning falls every `gap` s, always on an enemy: each of them in turn, the same one again and again if there is only one
    }
  },

  /* ---------------- PERKS ----------------
     After every wave you pick a perk. Each of the three waves of a stage: one of 3 STAT UPGRADES (`minor`) (picking the same one again stacks it. Damage reductions multiply: two of 5% let 90.25% through). hp = more max health, regen = health per second, dmg = bonus on ALL damage, reduce = less damage taken, specDur = seconds, charge = energy comes in this much faster, energy = room for more energy, only = the fighters who are offered it (the third one depends on who you play).
     The boss: first a choice of three PERKS (`major`): two random neutral ones and the one that only this boss gives (`boss` = whose it is; whoever has it already gets a third neutral one). Then a choice between the three perks of his own fighter (`unique`, `unique2`, `unique3`). After the last boss there is nothing left to choose.
     A perk you already own is never offered again this run. The three `wing` perks are neutral like the others, but nobody can wear two pairs.
     Developer mode offers every perk that has not been picked yet so any of them can be tested.
     All damage shares one bonus (`dmg`): melee, ranged, Ultimate, Special attacks, dogs, and the damaging perks below (Flamewalker, Demon's Fury, Baby Drake, Thunder Dashers, Necronomicon, Holy Ankh).
     `unique`, `unique2` and `unique3` are always offered and stack (Lone Wolf puts an end to Wolf Pack). Jaggy's is one more wolf; the Alpha Wolf's Animal Companion is a real dog for him too.
     Fighter-specific wording: a perk with `jaggy: { name, desc }` shows that text for Jaggy. */
  perks: {
    minor: [
      { id: 'hp',  name: 'Vitality',         desc: 'Max health +5%, you take 5% less damage, and you slowly heal: 1 more health every 5 seconds.', hp: 0.05, reduce: 0.05, regen: 0.2 },
      { id: 'dmg', name: 'Weapons Training', desc: 'All your damage +10%, and you attack 5% faster.', dmg: 0.10, speed: 0.05,
        jaggy: { name: 'Pack Training', desc: 'All your damage +10%, your wolves included, and you attack 5% faster.' } },
      { id: 'dur', name: 'Lasting Power',    desc: 'Your Ultimate ability lasts 2 seconds longer, and you gain energy 10% faster.', specDur: 2, charge: 0.1, only: ['john', 'jane', 'jaggy', 'juno', 'jacques', 'jackson'] },
      { id: 'energy', name: 'Energy Boost',  desc: 'Your maximum energy +10, and you gain energy 15% faster.', energy: 10, charge: 0.15, only: ['jones', 'jerome', 'jragon', 'jracula', 'jasper', 'jupiter'] }
    ],
    major: [
      { id: 'boots',   name: 'Feather Boots',    desc: 'Move 100% faster and jump twice; the second jump blows away whoever is below you.',
                        juno: { desc: 'Move 100% faster and jump three times; the second jump blows away whoever is below you.' } },
      { id: 'flame',   name: 'Flamewalker',      desc: 'Embers follow your feet for 5 seconds and set Frighters on fire.' },
      { id: 'thunder',       name: 'Thunder Dashers',  desc: 'Your dash goes 3x as far and turns into a bolt of lightning: it paralyses Frighters for 0.5s and deals 40 damage (scales with your damage).' },
      { id: 'heal',    name: 'Coat of Cure',     desc: 'Heal 0.6% of your max health every second, and twice as much once nobody has hit you for 5 seconds.' },
      { id: 'flameA',  name: "Demon's Fury", desc: 'You burn with an aura of flame that does 5 damage per second to nearby Frighters (scales with your damage) and sets them on fire.' },
      { id: 'guard',   name: 'Spirit Guard', boss: 'baron', desc: 'Every 6th Frighter attack is blocked by a shield: 80% less damage, and it cannot knock you down.' },
      { id: 'dog',      name: 'Animal Companion', desc: 'A loyal dog follows you and bites Frighters for you (its damage grows with yours).' },
      { id: 'drake',   name: 'Baby Drake',       desc: 'A tiny red dragon flies behind your head. With every ranged attack you make it spits a small fireball: 26 damage (scales with your damage), and it sets the Frighter on fire.',
                        jaggy: { desc: 'A tiny red dragon flies behind your head. With every Command you give it spits a small fireball: 26 damage (scales with your damage), and it sets the Frighter on fire.' },
                        jackson: { desc: 'A tiny red dragon flies behind your head. With every third lash of your lasso in a row it spits a small fireball: 26 damage (scales with your damage), and it sets the Frighter on fire.' } },
      { id: 'thorns',  name: 'Thorns Aura',      desc: 'Frighters that hurt you take triple that damage back.' },
      { id: 'necro',   name: 'Necronomicon', boss: 'zombieBoss',     desc: 'Every 8th Frighter you kill rises again and fights for you for 8s, the way it fought when it was alive (its damage scales with your damage).' },
      { id: 'ankh',    name: 'Holy Ankh', boss: 'pharaohBoss',        desc: 'Every 4th Frighter you hit directly bursts with holy light: 20 damage to it and everyone close by (scales with your damage).' },
      { id: 'spirit',  name: 'Spirit Guardian',  desc: 'A ghost appears just ahead of you and repeats the last hit of your melee combo for 225% damage, stunning whoever it strikes for 1.5 seconds.' },
      { id: 'vamp',    name: 'The Count\u2019s Presence', boss: 'vampireBoss', desc: 'Your melee attacks heal you for 4% of the damage they do.' },
      { id: 'icy',     name: 'Icy Touch',        desc: 'Your melee attacks slow whoever they hit by 50% for 4 seconds and do 5 damage a second to them meanwhile (scales with your damage).' },
      { id: 'shroud',  name: 'Shinigami\u2019s Shroud', boss: 'shinigami',  desc: 'Nobody can stand in your way. Every Frighter you walk through takes 28 damage (scales with your damage) and is slowed by 50% for 3 seconds.' },
      { id: 'agility', name: 'Hands of the Wolf', boss: 'werewolfBoss', desc: 'Your melee attacks are 30% faster.' },
      { id: 'effic',   name: 'Energy Efficiency', desc: 'Everything that costs energy costs 30% less, your Ultimate too.' },
      { id: 'hammer',  name: 'Enchanted Hammer', desc: 'A holy hammer circles you. Every Frighter minion it hits takes 26 damage (scales with your damage) and is stunned for 0.75 seconds.' },
      { id: 'berserk', name: 'Berserker\u2019s Blindness', desc: 'The lower your health, the more damage you do: up to 60% more just before you die.' },
      { id: 'gravebell', name: 'Grave Bell', desc: 'Every 8 seconds a bell tolls and stuns all Frighter minions for 1 second.' },
      { id: 'evade',   name: 'Ninja Tactics', desc: '22% chance that a Frighter attack misses you completely.' },
      { id: 'mecheye', name: 'Mechanical Eye', not: ['jaggy', 'jackson'], desc: 'Your projectiles do up to 90% more damage the further away the target is.' },
      { id: 'poison',  name: 'Poison Touch', desc: 'Every hit poisons: 2 damage per second (scales with your damage) and 10% slower, up to 10 times over. At 10 a Frighter minion cannot move at all.' },
      { id: 'monhand', name: 'The Monster\u2019s Hand', boss: 'frankBoss', desc: 'The hand crawls after you. It runs at the first Frighter minion it finds, grabs it, drags it back to you and holds it still, squeezing it for 15 damage per second (scales with your damage).' },
      { id: 'hex',     name: 'Witch\u2019s Hex', boss: 'witch', desc: 'Every 6 seconds a random Frighter minion turns into a harmless frog for 5 seconds.' },
      { id: 'ventdoll', name: 'Ventriloquist\u2019s Doll', boss: 'doll', desc: 'A small doll sits behind your shoulder and copies you: every projectile you shoot or throw is followed by a second one that does 30% of its damage.' },
      { id: 'stone',   name: 'Philosopher\u2019s Stone', road: true, desc: 'The next time you would die, you come back to life with half your health. Once. Carrying it costs you 25% of your maximum health.' },
      { id: 'dream',   name: 'Eyes of the Dreamer', boss: 'abyssBoss', desc: 'When you block an attack, all Frighter minions close in front of you are stunned for 1.25 seconds.' },
      { id: 'kraken',  name: 'Kraken\u2019s Tentacles', desc: 'Six tentacles grow out of your back. Now and then they strike whoever comes near you: 14 damage (scales with your damage), and they throw him back.' },
      { id: 'helper',  name: 'Jack\u2019s Little Helper', boss: 'jackBoss', desc: 'A tiny Jack walks behind you. For every 6 seconds that your energy is full he throws a pumpkin bomb at a random Frighter: 36 damage to everyone close by (scales with your damage).' },
      { id: 'blessing',  name: 'Jupiter\u2019s Blessing', desc: 'Lightning crackles round your hands. The last hit of your melee combo does 40% more damage and paralyses for 0.5 seconds, bosses too.' },
      { id: 'mirror',    name: 'Mirror Charm', desc: 'A silver mirror floats before your face: half of all projectiles that hit you from the front fly back instead, at triple damage.' },
      { id: 'magicskin', name: 'Magic Skin', desc: 'A ghostly shield soaks up 25 damage. It grows back after 8 seconds without being hit.' },
      { id: 'decoy',     name: 'Substitution Decoy', desc: 'When you dash, your little straw man grows and takes your place: Frighters go for it for 2 seconds. Ready again 6 seconds later.' },
      { id: 'emp',       name: 'EMP Apparatus', desc: 'A black cube hovers over your head. Every Special attack and Ultimate sends out a wave that stuns all Frighters: 1 second for every 100 energy spent.' },
      // the monsters on the road give these
      { id: 'stoneform',  name: 'Stone Form', road: true, desc: 'Tap Block twice: you turn to stone for 2 seconds. Nothing can hurt you, and you get 10% of your health back. Ready again after 15 seconds.' },
      { id: 'deathtouch', name: 'Death\u2019s Touch', road: true, desc: 'Every 5th hit you land on a Frighter minion kills it at once.' },
      { id: 'frenzy',     name: 'Blood Frenzy', road: true, desc: 'Every Frighter minion on the map makes you 3% faster: attacks and movement.' },
      { id: 'lurkfeet',   name: 'Lurker\u2019s Feet', road: true, desc: 'Press Jump while holding Block: you sink into a puddle and come up out of another one far away. Ready again after 5 seconds.' },
      // the wings: one pair fits on a back, so whoever has one is not offered another
      { id: 'demon',     name: 'Demon Wings',     wing: true, desc: 'All your damage +50%, and you can jump once more in mid-air.' },
      { id: 'angel',     name: 'Angel Wings',     wing: true, desc: 'You take 75% less damage, and you can jump once more in mid-air.' },
      { id: 'celestial', name: 'Celestial Wings', wing: true, desc: 'You gain 5 energy every second, and you can jump once more in mid-air.' }
    ],
    // the second choice after every boss: perks that belong to the fighter, always offered, and each stacks with itself. The first one: The numbers are for one copy; two copies do twice as much
    unique: {
      john:    { id: 'blade',    name: 'Art of the Blade',     desc: 'Melee attacks do 15% more damage and are 15% faster.', dmg: 0.15, speed: 0.15 },
      jane:    { id: 'ricochet', name: 'Ricochet Bullet',      desc: 'Every 5th bullet bounces and hits a second nearby Frighter.', every: 5, range: 300, depth: 110 },      // taken again: every 4th, 3rd, 2nd, then every bullet. range / depth = how far away the second enemy may be, along the street and across it
      jones:   { id: 'clear',    name: 'Clear Mind',           desc: 'You regain 2 more energy every second.', regen: 2 },
      jaggy:   { id: 'wolf',     name: 'Wolf Pack',            desc: 'One more wolf joins your pack, and all of them bite 20% harder.', bite: 0.2 },
      jerome:  { id: 'restore',  name: 'Restorative Mastery',  desc: 'Everything that heals you heals 50% more.', heal: 0.5 },
      juno:    { id: 'crit',     name: 'Deadly Precision',     desc: 'All your attacks have a 15% chance to land a critical hit for double damage.', chance: 0.15, mult: 2 },
      jragon:  { id: 'hellfire', name: 'Hellfire',             desc: 'Frighters you set on fire burn 1 second longer and take 3 more damage per second.', time: 1, dps: 3 },
      jracula: { id: 'taste',    name: 'Taste for Blood',      desc: 'Your Bloodthirst also grows with every Frighter on the screen, as if you had lost 5 more health for each.', hp: 5 },
      jacques: { id: 'anchor2',  name: 'Another Anchor',       desc: 'One more anchor flies with every anchor attack, a step further up or down the street.', dmg: 0.4, gap: 24 },      // dmg = the damage of every anchor but the first, x the normal one. gap = px between their paths
      jasper:  { id: 'lasting',  name: 'Lasting Reactions',    desc: 'Whenever your flasks apply a status effect (fire, poison, cold, paralysis), it lasts 50% longer, and all your damage is 10% higher.', more: 0.5, might: 0.1 },
      jackson: { id: 'chain',    name: 'Harvest Rhythm',       desc: 'From the 4th hit in a row on, every hit of the same combo does 4% more damage than the one before, without a limit.', from: 4, step: 0.04, gap: 1.5 },      // step = what every further hit adds (for one copy). gap = seconds between two hits after which the count starts again
      jupiter: { id: 'shock',    name: 'Lingering Shock',      desc: 'Every Frighter minion you paralyse stays paralysed 1 second longer, and all your damage is 10% higher.', time: 1, might: 0.1 }
    },
    // the second perk of every fighter, offered next to the one above. It stacks in the same way: two copies do twice as much, limits included
    unique2: {
      john:    { id: 'mastery',     name: 'Crossbow Mastery',   desc: 'Crossbow bolts do 150% more damage and pierce through 1 more Frighter. Every melee kill gives 2 bolts back.', dmg: 1.5, pierce: 1, back: 2 },
      jane:    { id: 'pointblank',  name: 'Point Blank',        desc: 'Bullets do up to 50% more damage the closer the target is. Every melee attack that hits gives 1 bullet back.', max: 0.5, near: 90, far: 420, back: 1 },      // near = the full bonus up to this distance (px), none from `far` on
      jones:   { id: 'weaver',      name: 'Weaver of Elements', desc: 'A spell is 40% stronger if it is not the same as the one before.', more: 0.4 },      // fireball, earthquake, spell sword, laser: damage. Blizzard: lasts longer. Nature shield: protects better, more damage
      jaggy:   { id: 'fullmoon',    name: 'Full Moon',          desc: 'Every kill in Werewolf form makes the transformation last 1 second longer, up to 12 seconds in all.', time: 1, max: 12 },
      jerome:  { id: 'judgement',   name: 'Mark of Judgement',  desc: 'Your first melee hit on a marked Frighter also causes a holy explosion: 40 damage to it and everyone close by (scales with your damage).', damage: 40, radius: 95, depth: 48, knockback: 170 },
      juno:    { id: 'shadowdance', name: 'Shadow Dance',       desc: 'Jumping to your kunai makes you unseen for 1.5 seconds, and your next attack does 150% more damage.', time: 1.5, dmg: 1.5 },
      jragon:  { id: 'scales',      name: 'Dragon Scales',      desc: 'You take 10% less damage, and every Frighter that lands a melee attack on you catches fire for 2 seconds (1 stack).', reduce: 0.1, stacks: 1, burn: 2 },      // every copy has a stack of its own, and the next blow winds it up again instead of adding one
      jracula: { id: 'vthrall',     name: 'Vampire Thrall',     desc: 'Every Frighter minion you kill yourself has a 20% chance to rise again and fight for you for 5 seconds.', chance: 0.2, life: 5, damage: 40, max: 4 },      // damage = of each of its blows, max = at once
      jacques: { id: 'duellist',    name: 'Duellist',           desc: 'Every rapier hit in a row on the same Frighter does 5% more damage than the one before, up to 50% more.', step: 0.05, max: 0.5 },
      jasper:  { id: 'stocktake',   name: 'Lab Stocktake',      desc: 'Every time you throw lab equipment or a flask, another random one flies after it for 40% of the damage.', dmg: 0.4 },
      jackson: { id: 'borntoride',  name: 'Born to Ride',       desc: 'Your horse stays 3 seconds longer and tramples whoever it runs into, for 200% of your melee damage.', time: 3, dmg: 2, reach: 44, depth: 24, again: 0.7 },      // again = seconds until it can trample the same one once more
      jupiter: { id: 'chainbolt',   name: 'Chain Lightning',    desc: 'Your lightning bolt jumps on to 1 more Frighter for 75% of its damage.', jumps: 1, dmg: 0.75, range: 260, depth: 100 }
    },
    // the third perk of every fighter, offered next to the other two. It stacks in the same way
    unique3: {
      john:    { id: 'riposte',    name: 'Riposte',            desc: 'Every time you successfully block an attack, there is a 15% chance you attack back for 50% of your current health in damage.', chance: 0.15, hp: 0.5 },      // chance and hp both add up with every copy. No other bonus changes the damage
      jane:    { id: 'demolition', name: 'Demolition Expert',  desc: 'Every 12th bullet that hits explodes: 45 damage to everyone close by (scales with your damage). Your grenade blasts are 20% bigger.', every: 12, damage: 45, radius: 85, wide: 0.2 },
      jones:   { id: 'battlemage', name: 'Battle Mage',        desc: 'For 8 seconds after every spell your staff hits 30% harder, and every blow that hits gives 1 more energy.', time: 8, dmg: 0.3, energy: 1 },
      jaggy:   { id: 'lonewolf',   name: 'Lone Wolf',          desc: 'Your wolves leave for good, and Wolf Pack is no longer offered. 20% more damage and 10% more health, and Command is your own leap. Every extra wolf you give up adds another 10% of both.',
                 more: '20% more damage and 10% more health.', dmg: 0.2, hp: 0.1, wolf: 0.1, leap: 0.5, wait: 2 },      // wolf = for every copy of Wolf Pack he had. more = the text once he has it. leap = damage of the leap, x Ravage. wait = seconds until the next
      jerome:  { id: 'guardangel', name: 'Guardian Angel',     desc: 'One more angel comes with your Ultimate, and all of them hit 10% harder.', angels: 1, dmg: 0.1 },
      juno:    { id: 'bounceknife', name: 'Bouncing Knives',   desc: 'Your kunai, shuriken and blow darts bounce on to 1 more Frighter for full damage. The dart poisons that one too.', bounces: 1, range: 300, depth: 110 },      // range / depth = how far away the next one may be
      jragon:  { id: 'moltencore', name: 'Molten Core',        desc: 'Your fireballs leave a burning pool on the ground for 3 seconds: 18 damage a second to whoever stands in it (scales with your damage), and it sets them on fire.', life: 3, dps: 18, radius: 70, depth: 26 },
      jracula: { id: 'bloodpact',  name: 'Blood Pact',         desc: 'Draining a Frighter to death gives you 50% more damage for 10 seconds.', dmg: 0.5, time: 10 },
      jacques: { id: 'deadweight', name: 'Dead Weight',        desc: 'Your anchor slows whoever it hits by 75% for 1 second, bosses by 40%.', slow: 0.75, boss: 0.4, time: 1 },
      jasper:  { id: 'chainreact', name: 'Chain Reaction',     desc: 'Your flasks do 40% more damage to Frighters that are already burning, poisoned, frozen or paralysed.', dmg: 0.4 },
      jackson: { id: 'hogtie',     name: 'Hogtie',             desc: 'Every time your lasso hits a Frighter minion there is a 10% chance that it is tied up for good and can do nothing any more.', chance: 0.1 },
      jupiter: { id: 'discharge',  name: 'Static Discharge',   desc: 'Every 5 seconds an electrical field breaks out of you: 10 damage to every Frighter close by (scales with your damage), and Frighter minions are stunned for 1 second.', every: 5, faster: 1, least: 1, damage: 10, stun: 1, radius: 130, depth: 60 }      // every further copy: `faster` seconds sooner, but never more often than every `least` seconds. Damage and stun stay as they are
    }
  },
  perkNums: {
    boots:   { speedBonus: 1, jumpMult: 0.95, pushRadius: 84, pushDepth: 44, push: 330, stun: 0.45 },       // jumpMult = power of the second jump as a fraction of the first; its puff of air shoves grounded minions within pushRadius away and does no damage
    flame:   { life: 5, dropEvery: 26, radius: 24, depth: 17, maxEmbers: 60, tick: 0.25 },          // an ember every dropEvery px walked; whoever touches one is set on fire (see `fire`). Flamewalker and Demon's Fury share ONE stack of fire: touching them again only starts its clock anew
    thunder: { distMult: 3, time: 0.2, damage: 40, stun: 0.5, width: 36 },          // the dash (global.dash) goes distMult times as far, in `time` seconds
    heal:    { pct: 0.006, calm: 5, mult: 2 },      // after `calm` s without being hit (a blow on his guard does not count) it heals `mult` times as much
    flameA:  { dps: 5, radius: 78, depth: 44, tick: 0.25 },
    guard:   { every: 6 },               // every `every`-th blow that would have reached him is caught by a shield, as if he had blocked it (global.block.reduce)
    thorns:  { reflect: 3 },
    necro:   { every: 8, life: 8, damage: 30, max: 3, speedMult: 1.7, minSpeed: 110, windupMult: 0.6, cooldownMult: 0.3, shotCooldownMult: 0.12 },  // every `every`-th enemy killed (never a boss) gets up again and fights for `life` s with its own moves (archers shoot, throwers throw, wolves pounce, bats dive); at most `max` at once. damage = of each blow or shot. The other numbers hurry it up a little, or a slow zombie would hardly reach anyone in 8 s
    ankh:    { every: 4, damage: 20, radius: 90, depth: 46, knockback: 150 },                                // counts enemies hit by the fighter's own blows and shots, not by fire, dogs, ghosts or the bursts themselves, so bursts never set each other off
    spirit:  { damageMult: 2.25, stun: 1.5, ahead: 74 },                                                            // the ghost's blow as a fraction of the real third hit; stun = seconds; ahead = how far in front it stands
    wings:   { jumpMult: 0.95, flap: 0.5 },      // the second jump, with one great beat of the wings: power as a fraction of the first, and how long the beat takes. Together with Feather Boots it is still one extra jump
    demon:   { dmg: 0.5 }, angel: { reduce: 0.75 }, celestial: { regen: 5 },
    berserk: { dmg: 0.6 },      // the most it adds, at 1% health; nothing at full health, and evenly in between
    gravebell: { every: 8, stun: 1 },      // only counts down to 0 and then waits until somebody is there to hear it
    evade:   { chance: 0.22 },
    mecheye: { max: 0.9, at: 380 },      // the full bonus from `at` px of flight on
    poison:  { dps: 2, slow: 0.1, max: 10, time: 5, boss: 0.5 },      // every hit is one more dose, and all of them last `time` s from the last hit on. Ten doses stop a minion altogether; a boss never loses more than `boss` of his speed
    monhand: { speed: 460, pull: 400, gap: 58, hold: 6, rest: 0.9, squeeze: 15 },      // gap = how far from the fighter it holds somebody still, for `hold` s at most. squeeze = damage a second meanwhile
    hex:     { every: 6, time: 5 },
    ventdoll: { dmg: 0.3 },      // the doll copies ordinary shots and Special ranged attacks that throw or shoot something. Not Ultimates, not pets
    vamp:    { steal: 0.04 },            // share of the damage of every melee attack (combo, in the air, dash attack) that comes back as health
    drake:   { damage: 26, speed: 430, gap: 0.3 },      // the Baby Drake's fireball: damage of the hit itself, px per second, and the least time between two (Jane's machine gun fires faster than a small dragon can breathe). It has a stack of fire of its own, which it can only renew
    icy:     { slow: 0.5, time: 4, dps: 5 },       // whoever a melee attack hits moves at `slow` x his speed for `time` s and takes `dps` damage a second, bosses too
    shroud:  { damage: 28, slow: 0.5, time: 3, again: 1.2 },      // the damage of walking through somebody, then slow x his speed for `time` s. again = seconds until the same enemy can be hurt like that once more
    agility: { speed: 0.3 },
    effic:   { reduce: 0.3 },
    hammer:  { damage: 26, stun: 0.75, radius: 78, depth: 20, speed: 3.1, again: 0.9 },      // radius = of its circle (px), speed = radians per second, again = seconds until it can hit the same enemy once more. Not bosses
    stone:   { hp: 0.5, time: 1.5, burst: 0.62, guard: 1.6 },      // comes back with hp x his health. time = seconds on the ground, burst = how long before the end the stone breaks, guard = seconds after that in which nothing can hurt him
    stoneform:  { time: 2, heal: 0.10, cooldown: 15 },
    deathtouch: { every: 5 },
    lurkfeet:   { cooldown: 5, far: 0.5 },      // far = at least this share of the field away
    frenzy:     { each: 0.03 },
    kraken:  { arms: 6, damage: 14, range: 140, depth: 52, every: [6.4, 9.0], knockback: 260, stun: 0.25 },      // every arm strikes the nearest enemy within `range` px once every `every` s (at random between the two)
    helper:  { every: 6, damage: 36, radius: 84, depth: 38, knockback: 240 },      // Jack's Little Helper: a bomb for every `every` seconds of full energy
    dream:   { stun: 1.25, range: 240, depth: 80 },     // range = how far in front of him (a quarter of the screen)
    blessing:  { dmg: 0.4, stun: 0.5 },          // the last hit of the melee combo on the ground
    mirror:    { chance: 0.5, mult: 3 },         // mult = the reflected shot does this many times its own damage
    magicskin: { shield: 25, wait: 8 },
    decoy:     { time: 2, wait: 6 },             // wait = seconds after the straw man is gone until the next one
    emp:       { per: 100 }                      // seconds of stun = energy spent / per
  },
  dogs: { damageFactor: 0.42, guard: 250, leash: 370, run: 330, stroll: 90, biteEvery: 0.7, cmdCooldownFloor: 0.2, biteHeight: 46 },   // a bite does damageFactor x the player's melee damage (with upgrades), one every biteEvery s. An enemy within `guard` px of the player is attacked until it is dead; a dog more than `leash` px from the player lets go and runs after him

  /* ---------------- STAGES ----------------
     minionHp  : hit points of every regular enemy this stage (John melee = 20 dmg, so 35 hp = 2 hits, 102 hp = 6 hits). On Normal no minion may die from a single ordinary melee hit of a fighter without perks: the strongest is Jracula near death (30)
     bossHp    : boss hit points
     dmgMult   : multiplier on all enemy damage this stage
     enemiesPerRound: [wave1, wave2, wave3]  - minions spawned per wave. The boss has a fight of his own after wave 3
     spawnInterval: seconds between spawns. enemiesPerRound x spawnInterval ~= 30-40s per round if you keep killing. There is no on-screen cap.
     minions / uncommon / rares : the four Frighter minions of the stage, the simplest first (this is also their order in the Compendium)
     waves : for each of the three waves how many of every hundred are of which kind. Wave 1 = mostly the simplest one, wave 2 = a third kind joins them, wave 3 = all four, with more of the difficult ones. The numbers are exact, only the order is drawn (dealWave in js/game.js).
             A stage without `waves` (The Road) draws each one by uncommonChance and rareChance.                                              */
  stages: [
    { id: 'grave', name: 'Gloomy Grave',        sub: 'The dead do not rest.',            tune: { hp: 1, boss: 1, dmg: 1, crowd: 1 }, spawnInterval: 1.0,
      minions: ['zombie'], uncommon: ['zombieThrower'], rares: ['zombieRunner', 'bloat'], boss: 'zombieBoss',
      waves: [{ zombie: 82, zombieThrower: 18 }, { zombie: 56, zombieThrower: 20, zombieRunner: 24 }, { zombie: 34, zombieThrower: 20, zombieRunner: 26, bloat: 20 }] },
    { id: 'desert', name: 'Dread Desert',      sub: 'Sand hides what was buried.',      tune: { hp: 1.15, boss: 1.25, dmg: 1.5, crowd: 1 }, spawnInterval: 1.0,
      minions: ['mummy'], uncommon: ['scarabs'], rares: ['mummyGrabber', 'pharaoh'],      boss: 'pharaohBoss',
      waves: [{ mummy: 80, scarabs: 20 }, { mummy: 50, scarabs: 20, mummyGrabber: 30 }, { mummy: 28, scarabs: 18, mummyGrabber: 24, pharaoh: 30 }] },
    { id: 'forest', name: 'Fright Forest',      sub: 'Something is following you.',      tune: { hp: 1, boss: 0.85, dmg: 0.8, crowd: 1 }, spawnInterval: 1.0,
      minions: ['skeleton'], uncommon: ['skeletonArcher'], rares: ['werewolf', 'stump'],    boss: 'werewolfBoss',
      waves: [{ skeleton: 82, skeletonArcher: 18 }, { skeleton: 60, skeletonArcher: 20, werewolf: 20 }, { skeleton: 28, skeletonArcher: 22, werewolf: 34, stump: 16 }] },
    { id: 'cave', name: 'Creepy Cavern',     sub: 'They have been waiting.',          tune: { hp: 1, boss: 1, dmg: 1.03, crowd: 1 }, spawnInterval: 1.0,
      minions: ['thrall'], uncommon: ['batMinion'], rares: ['vampire', 'priestess'],      boss: 'vampireBoss',
      waves: [{ thrall: 80, batMinion: 20 }, { thrall: 56, batMinion: 20, vampire: 24 }, { thrall: 40, batMinion: 22, vampire: 30, priestess: 8 }] },
    { id: 'lab', name: 'Lurking Laboratory', indoor: true, sub: 'He never cleaned up after himself.', tune: { hp: 1, boss: 1, dmg: 0.82, crowd: 1 }, spawnInterval: 1.0,      // (the slimes are the rare ones here: every big one is seven in the end)
      minions: ['mutant'], uncommon: ['horror'], rares: ['tesla', 'slimeL'],      boss: 'frankBoss',
      waves: [{ mutant: 78, horror: 22 }, { mutant: 58, horror: 24, tesla: 18 }, { mutant: 24, horror: 32, tesla: 24, slimeL: 20 }] },
    { id: 'farm', name: 'Harrowing Harvest', sub: 'Nobody lives here any more.',      tune: { hp: 1, boss: 1, dmg: 0.79, crowd: 1 }, spawnInterval: 1.0,
      minions: ['farmer'], uncommon: ['crow'], rares: ['beast', 'stalker'],      boss: 'jackBoss',
      waves: [{ farmer: 80, crow: 20 }, { farmer: 56, crow: 22, beast: 22 }, { farmer: 34, crow: 20, beast: 20, stalker: 26 }] },
    { id: 'village', name: 'Vile Village', sub: 'Do not let her see you.', tune: { hp: 1, boss: 0.92, dmg: 0.82, crowd: 1 }, spawnInterval: 1.0,
      minions: ['yureiChild'], uncommon: ['onryo'], rares: ['jorogumo', 'lantern'],    boss: 'shinigami',
      waves: [{ yureiChild: 76, onryo: 24 }, { yureiChild: 46, onryo: 36, jorogumo: 18 }, { yureiChild: 36, onryo: 34, jorogumo: 22, lantern: 8 }] },
    { id: 'port', name: 'Haunted Harbour',   sub: 'The drowned have come ashore.',    tune: { hp: 1, boss: 1, dmg: 0.8, crowd: 1 }, spawnInterval: 1.0,
      minions: ['pirate'], uncommon: ['pirateGunner'], rares: ['octopus', 'brute'],     boss: 'abyssBoss',
      waves: [{ pirate: 82, pirateGunner: 18 }, { pirate: 66, pirateGunner: 20, octopus: 14 }, { pirate: 48, pirateGunner: 22, octopus: 16, brute: 14 }] },
    { id: 'hell', name: 'Demon\'s Inferno',   sub: 'Hell has been waiting for you.',   tune: { hp: 1, boss: 1, dmg: 0.93, crowd: 1 }, spawnInterval: 1.0,
      minions: ['hellhound'], uncommon: ['imp'], rares: ['magma', 'tridentDemon'], boss: 'dragonBoss',
      waves: [{ hellhound: 80, imp: 20 }, { hellhound: 56, imp: 22, magma: 22 }, { hellhound: 36, imp: 20, magma: 20, tridentDemon: 24 }] },
    /* The last stage, the hidden one. supplies: during the boss fight something useful appears every `every` seconds (ammo, or a heart with chance `heart`). No perk after its boss: the run is over */
    { id: 'heaven', name: 'Fallen Heaven',     sub: 'Nobody answered.',                  tune: { hp: 1, boss: 1, dmg: 1.07, crowd: 1 }, spawnInterval: 1.0,
      minions: ['fallenAngel'], uncommon: ['fallenAngelSpear'], rares: ['fallenAngelArcher', 'choir'], boss: 'corruptedGod',
      waves: [{ fallenAngel: 78, fallenAngelSpear: 22 }, { fallenAngel: 52, fallenAngelSpear: 26, fallenAngelArcher: 22 }, { fallenAngel: 38, fallenAngelSpear: 28, fallenAngelArcher: 26, choir: 8 }], supplies: { every: 14, heart: 0.35 } },
    // The Road: not a stage one can choose, only the place where chance encounters happen
    { id: 'road', name: 'The Road', sub: 'It is a long way in the dark.', road: true, tune: { hp: 1, boss: 1, dmg: 1, crowd: 0.8 }, spawnInterval: 0.9, uncommonChance: 0.2, rareChance: 0.3, minions: ['zombie'], uncommon: ['zombieThrower'], rares: ['zombieRunner'] },
    { id: 'swamp', name: 'Spooky Swamp',      sub: 'Do not listen to the laughing.',   tune: { hp: 1, boss: 1, dmg: 0.98, crowd: 1 }, spawnInterval: 1.0,
      minions: ['toad', 'gspider'], uncommon: ['moth'], rares: ['leech'], boss: 'witch',
      waves: [{ toad: 60, gspider: 40 }, { toad: 40, gspider: 36, moth: 24 }, { toad: 32, gspider: 32, moth: 22, leech: 14 }] },
    { id: 'castle', name: 'Cursed Castle', indoor: true, sub: 'He was betrayed. He has not forgotten.', tune: { hp: 1, boss: 1, dmg: 0.8, crowd: 1 }, spawnInterval: 1.0,
      minions: ['spectre'], uncommon: ['ghost'], rares: ['butler', 'armour'], boss: 'baron',
      waves: [{ spectre: 80, ghost: 20 }, { spectre: 62, ghost: 22, butler: 16 }, { spectre: 20, ghost: 24, butler: 26, armour: 30 }] },
    { id: 'carnival', name: 'Creepy Carnival', sub: 'The show was never over.', tune: { hp: 1, boss: 1, dmg: 0.86, crowd: 1 }, spawnInterval: 1.0,
      minions: ['clown'], uncommon: ['jester'], rares: ['monkey', 'jackbox'], boss: 'doll',
      waves: [{ clown: 76, jester: 24 }, { clown: 50, jester: 30, monkey: 20 }, { clown: 24, jester: 34, monkey: 14, jackbox: 28 }] },
    // The Road by day: only for the tutorial (startLesson in js/game.js). Always the last one in this list
    { id: 'lesson', name: 'The Road by day', sub: '', road: true, tune: { hp: 1, boss: 1, dmg: 1, crowd: 1 }, spawnInterval: 1, uncommonChance: 0, rareChance: 0, minions: ['strawman'], uncommon: [], rares: [] }
  ],

  /* ---------------- ENEMIES ----------------
     hpMult   : multiplies the stage's minionHp (bosses use the stage bossHp)
     dmg      : flyers only: damage of a dive (x stage dmgMult). Touching an enemy never hurts
     speed    : walking speed
     hold     : (chase) how close it comes before it strikes, as a part of its reach (default 0.55). The spear keeps its distance
     ai       : 'chase' walks at the player; 'ranged' keeps its distance (keepDist)
     swing    : melee swing - { windup (the warning), recover, dmg, cooldown }. Its reach is measured from the sprite (sprites/layouts.js, `hit`)
     abilities: special moves, each on its own cooldown [min,max]; windup = warning time before it happens
                types: shoot (straight projectiles), lob (gravity-arc projectile: shot 'rock' or 'arrow'), grab (bandage that pulls you in),
                       smite (red lightning on the player: the marker follows for `follow` seconds, then stays; it hits after `windup`), hurl (a thunderbolt thrown in a straight line; the line shows, and stops turning `lock` seconds before the throw),
                       summon, pounce, howl, suck, bats, slam (leaps out of sight and lands on a marked spot), dash (rushes in and slashes)                     */
  /* BOSS PHASE 2: `phase2` on a boss. It starts when the boss drops to `at` of its health and is shown by an aura in the colour `aura` (r,g,b).
     every = pause between two special moves (it only starts to run when the last one is completely over), first = delay before the first one, warn = how long the marker shows before the hit (never shortened by difficulty).
     Every boss has two special moves and takes turns with them: first the one below, then `alt`, and so on. There are never two at once.
     graves: 3 zombies climb out of the ground.  sunbeam: a beam falls on a marked spot.  leap: a marked, slashing leap (and his howl calls werewolves).
     swarm: he turns into a bat out of reach until all `bats` are dead (at most `divers` swoop at once); the timer restarts when he lands.
     wave: a tidal wave rolls in from behind the boss; only its front hurts, and a jump of more than `height` px clears it.
     fury: he screams with his arms out and red lightning strikes marked spots for `time` seconds, one every `gap` s, `aimed` of them at the player.
     pillars: fire bursts from marked spots for `time` seconds, one every `gap` s, `aimed` of them at the player.
     alt: the second special move (windup = how long he prepares before anything can hurt)
       bone : he takes a bone out of the coffin and throws it at where the player stands: it flies in an arc (speed, gravity).
       ray  : he levels the ankh, a lane on the floor shows where (warn), then an energy beam crosses the screen for `time` s. `depth` = how far to either side of him it reaches across the street, `line` = how fast he lines up before that.
       gust : he crosses his arms, then howls a blast of air straight ahead: speed, depth, height, push = how hard it shoves.
       dark : he laughs and the screen goes black for `time` s (fadeIn, fadeOut). Only he stays visible, everything goes on.
       rain : it rains for `time` s; meanwhile everybody walks at `slow` x speed (dashes and jumps are not slower).
       laser: he hovers at the right edge (height) and burns the ground for `time` s. The beam goes for where the player was `delay` s ago and moves at `speed` px/s at most, so quick moves shake it off. radius = the burning spot, tick = seconds between hits.
       whirl: he lifts the scythe level and spins for `time` s, after the player all the while.
       host : `count` corrupted angels come down from the sky and fight as ordinary enemies. Not used while `max` or more of the last ones are still alive.  */
  enemies: {
    strawman:      { sprite: 'strawman', speed: 0, dmg: 0, hpMult: 1, dummy: true },      // the straw dummy of the tutorial
    /* ---------------- THE FOURTH FRIGHTER MINION OF EVERY STAGE (v109) ----------------
       mind = has a head of its own (MINDS in js/game.js). solo = never more than one of them at a time. risenAs = as whom he comes back when a perk raises him from the dead. Damage x the dmgMult of the stage, as everywhere */
    // bursts `fuse` s after he has been killed (the ring shows it): dmg to Fighters, `friends` = share of their health that other Frighters lose, boss = damage to a boss
    bloat:         { sprite: 'bloat',     speed: 38, dmg: 0, hpMult: 1.1, ai: 'chase', burst: { fuse: 0.85, radius: 92, depth: 40, dmg: 17, friends: 0.5, boss: 40 }, swing: { windup: 0.55, recover: 0.45, dmg: 8, cooldown: 1.2 } },
    // nibble: dmg every `tick` s to whoever stands in them. Ordinary blows count `lightHit`, shots, special attacks and the last blow of a combo `heavy`
    scarabs:       { sprite: 'scarabs',   speed: 84, dmg: 0, hpMult: 0.9, ai: 'chase', stop: 8, noBody: true, noGrab: true, mind: 'scarabs', risenAs: 'mummy', nibble: { tick: 0.55, dmg: 3, r: 46, depth: 18, lightHit: 0.55, heavy: 1.7 } },
    // grasp: near = he wakes up when somebody is this close (or after `nap` s). The roots come up in the ring and hold whoever stands there for `hold` s or until he has struck `hits` times
    stump:         { sprite: 'stump',     speed: 44, dmg: 0, hpMult: 1.3, ai: 'chase', mind: 'stump', swing: { windup: 0.55, recover: 0.45, dmg: 13, cooldown: 1.2 }, grasp: { near: 105, nap: 8, range: 340, every: [4.5, 6.5], windup: 0.95, r: 44, dmg: 7, hold: 4, hits: 2 } },
    // mend: heals one Frighter within `range` px by `heal` of his health a second
    priestess:     { sprite: 'priestess', speed: 62, dmg: 0, hpMult: 1.15, ai: 'ranged', keepDist: 270, solo: true, mind: 'priestess', risenAs: 'thrall', mend: { range: 420, heal: 0.09 } },
    // zap: everything within the ring gets dmg and cannot move for `numb` s; a jump clears it. back = what it costs to strike him by hand while he glows
    tesla:         { sprite: 'tesla',     speed: 46, dmg: 0, hpMult: 1.15, ai: 'chase', stop: 56, mind: 'tesla', risenAs: 'mutant', zap: { near: 96, windup: 1.15, radius: 112, depth: 44, dmg: 18, numb: 0.5, back: 7, every: [2.0, 3.2] } },
    // ram = head down along the lane that shows. kick = for whoever stands behind him. turn = how long he takes to turn round
    beast:         { sprite: 'beast',     speed: 46, dmg: 0, hpMult: 1.4, ai: 'chase', mind: 'beast', risenAs: 'farmer', ram: { range: 380, windup: 0.85, lock: 0.25, speed: 520, reach: 360, depth: 22, dmg: 20, every: [2.6, 4.0], turn: 0.7 }, kick: { reach: 60, windup: 0.42, dmg: 15, rest: 0.9 } },
    // light: Frighters within `radius` px walk `speed` times as fast, until she has lost all but `at` of her health; then the lantern breaks and she attacks herself (`angry` = her speed)
    lantern:       { sprite: 'lantern',   speed: 58, dmg: 0, hpMult: 1.2, ai: 'ranged', keepDist: 230, solo: true, noBody: true, mind: 'lantern', light: { radius: 230, speed: 1.4, at: 0.6, angry: 92 }, swing: { windup: 0.45, recover: 0.4, dmg: 14, cooldown: 1.0 } },
    // claw: nothing from the front gets through, except from the moment he strikes until he has got his breath back (`tired` s)
    brute:         { sprite: 'brute',     speed: 36, dmg: 0, hpMult: 1.5, ai: 'chase', noGrab: true, mind: 'brute', claw: { reach: 72, windup: 0.8, tired: 1.6, turn: 0.75, dmg: 23 }, swing: { windup: 0.8, recover: 0.5, dmg: 23, cooldown: 1.4 } },
    // trail: a patch of fire every `step` px, burning for `time` s
    magma:         { sprite: 'magma',     speed: 58, dmg: 0, hpMult: 1.1, ai: 'chase', mind: 'magma', swing: { windup: 0.55, recover: 0.45, dmg: 13, cooldown: 1.4 }, trail: { step: 46, time: 4, r: 34, dmg: 4 } },
    // song: after `time` s `count` Frighters within `range` px get a shield worth `ward` of their health for `last` s
    choir:         { sprite: 'choir',     speed: 64, dmg: 0, hpMult: 0.8, ai: 'ranged', keepDist: 290, solo: true, noBody: true, heavenly: true, mind: 'choir', risenAs: 'fallenAngel', song: { time: 1.7, range: 420, count: 3, ward: 0.4, last: 8, every: [4.5, 6.0] } },
    // drink: `drain` points of energy a second for `hold` s, or until she has been hit `hits` times
    leech:         { sprite: 'leech',     speed: 112, dmg: 0, hpMult: 1.0, ai: 'chase', mind: 'leech', risenAs: 'toad', drink: { windup: 0.5, drain: 13, hold: 3.5, hits: 3 } },
    // serve: fast = share of knives, forks and spoons (two at a time, straight), wine = share of goblets (a puddle for `poolT` s, `slow` x speed); the rest are plates and bowls in an arc
    butler:        { sprite: 'butler',    speed: 50, dmg: 0, hpMult: 0.95, ai: 'ranged', keepDist: 290, mind: 'butler', risenAs: 'spectre', serve: { every: [2.4, 3.8], windup: 0.65, fast: 0.45, wine: 0.2, speed: 430, dmg: 7, crock: 12, radius: 40, pool: 44, poolT: 6, slow: 0.55 } },
    // steal: `share` of the ammo or of the energy. run = how fast he makes off with it
    monkey:        { sprite: 'monkey',    speed: 138, dmg: 0, hpMult: 0.8, ai: 'chase', mind: 'monkey', steal: { windup: 0.34, dmg: 4, share: 0.5, run: 150 }, swing: { windup: 0.4, recover: 0.35, dmg: 8, cooldown: 1.0 } },

    zombie:        { sprite: 'zombie',         speed: 42,  dmg: 0,  hpMult: 1.0, ai: 'chase', swing: { windup: 0.5, recover: 0.4, dmg: 8, cooldown: 0.9 } },
    zombieThrower: { sprite: 'zombie_thrower', speed: 34,  dmg: 0,  hpMult: 1.0, ai: 'ranged', keepDist: 280,
                     abilities: [ { type: 'lob', shot: 'rock', interval: [2.6, 4], windup: 0.6, speed: 300, gravity: 520, dmg: 10 } ] },
    zombieRunner:  { sprite: 'zombie_runner',  speed: 105, dmg: 0,  hpMult: 0.95, ai: 'chase', swing: { windup: 0.32, recover: 0.35, dmg: 9, cooldown: 0.8 } },
    zombieBoss:    { sprite: 'zombie_boss',    boss: true,
                     phase2: { at: 0.5, aura: '170,255,60', kind: 'graves', every: 4.5, first: 1.5, windup: 0.9, spawn: ['zombie', 'zombieRunner', 'zombieThrower'], climb: 1.7,
                               alt: { kind: 'bone', windup: 1.25, speed: 430, gravity: 620, dmg: 30 } },
                     title: 'THE GRAVE GIANT', speed: 34, dmg: 0, ai: 'chase', swing: { windup: 0.75, recover: 0.6, dmg: 20, cooldown: 0.9 } },

    mummy:         { sprite: 'mummy',          speed: 42,  dmg: 0, hpMult: 1.1, ai: 'chase', swing: { windup: 0.55, recover: 0.45, dmg: 12, cooldown: 1.0 } },
    mummyGrabber:  { sprite: 'mummy_grabber',  speed: 36,  dmg: 0,  hpMult: 1.1, ai: 'chase', swing: { windup: 0.55, recover: 0.45, dmg: 10, cooldown: 1.0 },
                     abilities: [ { type: 'grab', interval: [4, 6], windup: 0.6, range: [90, 400], speed: 360, dmg: 5, pullSpeed: 420, pullTime: 0.8 } ] },
    pharaoh:       { sprite: 'pharaoh',        speed: 34,  dmg: 0, hpMult: 1.5, ai: 'ranged', keepDist: 270,
                     abilities: [ { type: 'shoot', interval: [3.5, 5], windup: 0.7, count: 1, spread: 0, speed: 200, dmg: 12 } ] },
    pharaohBoss:   { sprite: 'pharaoh_boss',   boss: true,
                     phase2: { at: 0.5, aura: '255,196,50', kind: 'sunbeam', every: 4.5, first: 1.5, windup: 0.6, warn: 1.0, beam: 0.55, radius: 64, dmg: 48,
                               alt: { kind: 'ray', windup: 1.15, line: 0.4, warn: 0.75, time: 0.6, depth: 17, dmg: 44 } },
                     title: 'THE CURSED PHARAOH', speed: 36, dmg: 0, ai: 'ranged', keepDist: 260,
                     abilities: [ { type: 'shoot',  interval: [2.6, 3.6], windup: 0.7, count: 5, spread: 0.22, speed: 200, dmg: 14 },
                                  { type: 'summon', interval: [12, 15],   windup: 1.0, spawn: ['mummy'], count: 3, max: 6 } ] },

    skeleton:      { sprite: 'skeleton',       speed: 85, dmg: 0,  hpMult: 1.0, ai: 'chase', swing: { windup: 0.6, recover: 0.45, dmg: 10, cooldown: 1.0 } },
    skeletonArcher:{ sprite: 'skeleton_archer', speed: 60, dmg: 0, hpMult: 0.9, ai: 'ranged', keepDist: 300,
                     abilities: [ { type: 'lob', shot: 'arrow', interval: [2.8, 4.2], windup: 0.7, speed: 420, gravity: 300, dmg: 8 } ] },
    werewolf:      { sprite: 'werewolf',       speed: 130, dmg: 0, hpMult: 1.4, ai: 'chase', swing: { windup: 0.38, recover: 0.4, dmg: 12, cooldown: 0.9 },
                     abilities: [ { type: 'pounce', interval: [3, 5], windup: 0.55, range: [120, 380], leapTime: 0.55, dmg: 13 } ] },
    werewolfBoss:  { sprite: 'werewolf_boss',  boss: true,
                     phase2: { at: 0.5, aura: '255,50,40', kind: 'leap', every: 2.5, first: 1.5, warn: 0.95, lockAt: 0.35, flight: 0.5, height: 150, maxDist: 560, radius: 84, dmg: 42, howlSpawn: { type: 'werewolf', perSide: 2 },
                               alt: { kind: 'gust', windup: 0.95, speed: 540, depth: 34, height: 96, push: 900, dmg: 34 } },
                     title: 'THE ALPHA WOLF', speed: 120, dmg: 0, ai: 'chase', swing: { windup: 0.45, recover: 0.45, dmg: 22, cooldown: 0.9 },
                     abilities: [ { type: 'pounce', interval: [4, 6],   windup: 0.55, range: [120, 400], leapTime: 0.6, dmg: 24 },
                                  { type: 'howl',   interval: [14, 18], windup: 1.3 } ] },

    thrall:        { sprite: 'thrall',         speed: 66,  dmg: 0, hpMult: 1.0, ai: 'chase', swing: { windup: 0.5, recover: 0.45, dmg: 18, cooldown: 0.8 } },
    batMinion:     { sprite: 'bat',            flyer: true, speed: 190, dmg: 10, hpMult: 0.42, ai: 'flyer' },     // swoops down at the player, then flies off
    vampire:       { sprite: 'vampire',        speed: 70,  dmg: 0, hpMult: 1.4, ai: 'chase', swing: { windup: 0.42, recover: 0.42, dmg: 12, cooldown: 0.9 },
                     abilities: [ { type: 'suck', interval: [4, 6], windup: 0.45, range: [100, 320], leapTime: 0.55, tick: 0.5, tickDmg: 4, latchTime: 3, heal: 6, breakHits: 3 } ] },
    vampireBoss:   { sprite: 'vampire_boss',   boss: true,
                     phase2: { at: 0.5, aura: '255,40,140', kind: 'swarm', every: 4.5, first: 1.5, bats: 20, gap: 0.22, divers: 4, dmg: 8, height: 292,
                               alt: { kind: 'dark', windup: 1.0, fadeIn: 0.35, time: 2, fadeOut: 0.6 } },
                     title: 'THE COUNT', speed: 62, dmg: 0, ai: 'chase', swing: { windup: 0.5, recover: 0.45, dmg: 22, cooldown: 0.9 },
                     abilities: [ { type: 'suck', interval: [6, 8],   windup: 0.45, range: [100, 340], leapTime: 0.55, tick: 0.5, tickDmg: 6, latchTime: 3, heal: 20, breakHits: 4 },
                                  { type: 'bats', interval: [10, 13], windup: 1.0, count: 5, speed: 250, dmg: 12 } ] },

    mutant:    { sprite: 'mutant',     speed: 42,  dmg: 0, hpMult: 1.0, ai: 'chase', swing: { windup: 0.6, recover: 0.5, dmg: 17, cooldown: 1.1 } },
    ghost:         { sprite: 'ghost',          flyer: true, speed: 158, dmg: 10.5, hpMult: 0.7, ai: 'flyer', alpha: 0.86, noBody: true },     // drifts overhead, howls, then swoops
    farmer:        { sprite: 'farmer',         speed: 42,  dmg: 0, hpMult: 1.0, ai: 'chase', swing: { windup: 0.6, recover: 0.5, dmg: 17, cooldown: 1.1 } },     // haunted scarecrow in a straw hat: swings its arms
    crow:          { sprite: 'crow',           flyer: true, speed: 165, dmg: 13, hpMult: 0.7, ai: 'flyer' },     // circles overhead, caws, then swoops
    stalker:       { sprite: 'stalker',        speed: 84,  dmg: 0, hpMult: 1.25, ai: 'chase', swing: { windup: 0.5, recover: 0.45, dmg: 13, cooldown: 1.6 },     // scarecrow with one huge claw
                     abilities: [ { type: 'dash', interval: [5, 5], windup: 0.6, range: [0, 460], speed: 640, maxTime: 0.55, reach: 96, dmg: 24 } ] },
    /* JACK THE REAPER. reach = his arm grows out in front of him, `length` px from where he stands; the lane shows, and he stops turning `lock` s before it comes. Whoever it catches is hurt and dragged to him (block it, jump over it or step out of the lane).
       pumpkin (phase 2) = a pumpkin bomb: the ring shows where it will land and stops following `lock` s before the throw; it goes off when it touches somebody or the ground. harvest = all claws out, across the screen and out of it, gone for `wait` s, then back along the line the player is on (shown for the last `show` s) */
    jackBoss:      { sprite: 'jack', boss: true, title: 'JACK THE REAPER',
                     phase2: { at: 0.5, aura: '255,130,30', kind: 'pumpkin', every: 4.2, first: 1.5, windup: 1.15, lock: 0.3, speed: 430, gravity: 900, radius: 84, dmg: 33,
                               alt: { kind: 'harvest', windup: 1.0, speed: 860, wait: 1.0, show: 0.7, depth: 24, dmg: 31 } },
                     speed: 66, dmg: 0, ai: 'chase', swing: { windup: 0.62, recover: 0.55, dmg: 23, cooldown: 1.1 },
                     abilities: [ { type: 'reach', interval: [3.4, 5.0], windup: 0.85, lock: 0.35, length: 320, speed: 900, back: 760, pull: 620, depth: 18, dmg: 19 } ] },

    /* THE PATCHWORK GIANT. charge = head down along the lane that shows, until he reaches the edge of the screen; he stops turning `lock` s before he starts. Below half health he pulls off the hand he does not hit with and throws it (haste = from then on his charges come that much sooner).
       frankHand: `minor` = a boss with a (small) bar of its own, hpMult x the boss's health. loose = runs about at `speed`, crouches `windup` s and jumps. Every `again` s it goes for the collar instead (red ring for `tell` s): whoever it gets is dragged to its owner, for `hold` s at most */
    frankBoss:     { sprite: 'frank', boss: true, title: "THE PROFESSOR'S MONSTER", thump: 88,
                     phase2: { at: 0.5, aura: '120,230,120', kind: 'hand', every: 9999, first: 0.4, windup: 1.7, haste: 0.75 },
                     speed: 56, dmg: 0, ai: 'chase', swing: { windup: 0.75, recover: 0.65, dmg: 26, cooldown: 1.1 },
                     abilities: [ { type: 'charge', interval: [4.2, 6.2], windup: 1.0, lock: 0.35, speed: 640, depth: 26, dmg: 28 } ] },
    frankHand:     { sprite: 'frankhand', boss: true, minor: true, title: 'THE HAND', hpMult: 0.24, speed: 330, dmg: 0, ai: 'chase',
                     loose: { range: 330, windup: 0.4, leap: 0.4, dmg: 12, tell: 0.7, grabDmg: 7, pull: 250, hold: 2, first: [3, 4.5], again: [8, 11] } },
    /* slimes: hop = the only way they move, up to `range` px at a time; they hurt when they land on somebody. split = what it falls apart into, twice */
    slimeL:        { sprite: 'slime_l', noGrab: true, speed: 0, dmg: 0, hpMult: 0.9,  ai: 'chase', split: 'slimeM', hop: { every: [0.9, 1.6], range: 230, time: 0.78, dmg: 14 } },
    slimeM:        { sprite: 'slime_m', speed: 0, dmg: 0, hpMult: 0.4,  ai: 'chase', split: 'slimeS', hop: { every: [0.8, 1.5], range: 200, time: 0.68, dmg: 9 } },
    slimeS:        { sprite: 'slime_s', speed: 0, dmg: 0, hpMult: 0.15, ai: 'chase', hop: { every: [0.7, 1.3], range: 170, time: 0.58, dmg: 5 } },

    // ---- the village. veil = she walks slowly behind her hair until somebody comes within `near` px; then it flies up (`time` s) and she is `speed` times as fast, until he is further than `far` px away
    yureiChild:    { sprite: 'crawler', speed: 158, dmg: 0, hpMult: 0.75, ai: 'chase', swing: { windup: 0.42, recover: 0.4, dmg: 12, cooldown: 1.1 } },
    onryo:         { sprite: 'onryo',   speed: 40,  dmg: 0, hpMult: 1.15, ai: 'chase', veil: { near: 160, far: 290, time: 0.5, speed: 2.5 }, swing: { windup: 0.45, recover: 0.45, dmg: 17, cooldown: 0.9 } },
    jorogumo:      { sprite: 'spider',  noGrab: true, speed: 62,  dmg: 0, hpMult: 1.5,  ai: 'ranged', brave: true, keepDist: 330, swing: { windup: 0.55, recover: 0.5, dmg: 17, cooldown: 1.2 },      // stays where she is and throws webs (half speed for 1 s); close up she uses her legs
                     abilities: [ { type: 'shoot', interval: [2.8, 4.2], windup: 0.8, count: 1, spread: 0, speed: 330, dmg: 8, kind: 'webball', min: 140 } ] },
    /* THE SHINIGAMI floats, a katana in each hand. whirl = he spins after the player for `time` s. swordrain = both swords go up, and for `time` s one comes down every `gap` s where somebody stands (the ring shows it `warn` s before). flurry = down the lane that shows, both blades going */
    shinigami:     { sprite: 'shinigami', boss: true, title: 'THE SHINIGAMI',
                     phase2: { at: 0.5, aura: '255,44,60', kind: 'swordrain', every: 4.5, first: 1.2, windup: 0.9, time: 5, gap: 0.46, warn: 0.95, radius: 36, dmg: 24,
                               alt: { kind: 'flurry', windup: 1.0, speed: 780, depth: 23, dmg: 31 } },
                     speed: 70, dmg: 0, ai: 'chase', swing: { windup: 0.58, recover: 0.55, dmg: 23, cooldown: 1.1 },
                     abilities: [ { type: 'whirl', interval: [4.4, 6.2], windup: 0.8, time: 2, speed: 200, radius: 112, depth: 36, tick: 0.8, dmg: 20 } ] },

    // ---- the monsters on the road (campaign.meets.monster): weaker than the boss of a stage
    /* THE GARGOYLE is up out of reach half of the time (only an attack in the air gets him there). shell = he lands, turns to stone for `time` s and gets `heal` of his health back, never more than half of it */
    gargoyle:      { sprite: 'gargoyle', boss: true, hpMult: 0.85, title: 'THE GARGOYLE',
                     phase2: { at: 0.5, aura: '255,70,50', kind: 'shell', every: 9, first: 0.3, windup: 0, time: 2, heal: 0.07 },
                     speed: 118, dmg: 0, ai: 'chase', brain: 'gargoyle',
                     abilities: [ { type: 'swoop', interval: [2.5, 3.6], windup: 0.72, lock: 0.22, speed: 640, dmg: 15 }, { type: 'rock', interval: [4.8, 6.6], windup: 1.0, lock: 0.27, flight: 0.6, radius: 54, dmg: 16 } ] },
    /* THE MASKED MURDERER. combo = axe, cleaver, both. cleaver = flies `reach` px down the lane that shows, hangs there `hang` s and comes back. blink = he is gone for `wait` s and appears in the ring (which stops following `lock` s before), spinning */
    murderer:      { sprite: 'murderer', boss: true, title: 'THE MASKED MURDERER',
                     phase2: { at: 0.5, aura: '255,44,60', kind: 'blink', every: 5, first: 1.2, windup: 0.75, wait: 1.0, lock: 0.4, time: 0.85, radius: 112, depth: 38, tick: 0.9, dmg: 18 },
                     speed: 64, dmg: 0, ai: 'chase', stop: 78, combo: { near: 104, reach: [112, 104, 118], dmgs: [9, 9, 13], rest: 1.0 },
                     abilities: [ { type: 'cleaver', interval: [4.2, 6.0], windup: 0.9, lock: 0.35, reach: 440, speed: 720, hang: 0.3, back: 620, depth: 18, dmg: 12 } ] },

    /* THE SWAMP LURKER. lunge = flat out along the lane that shows, `reach` px. brood = `count` puddles open round him and one of his small ones climbs out of each (not while more than `most` of them are left) */
    lurker:        { sprite: 'lurker', boss: true, title: 'THE SWAMP LURKER',
                     phase2: { at: 0.5, aura: '120,220,90', kind: 'brood', every: 7, first: 0.4, windup: 1.0, count: 4, most: 1, minion: 'lurkling', climb: 1.3 },
                     speed: 64, dmg: 0, ai: 'chase', swing: { windup: 0.55, recover: 0.5, dmg: 21, cooldown: 0.9 },
                     abilities: [ { type: 'lunge', interval: [2.8, 4.0], windup: 0.85, lock: 0.28, speed: 940, reach: 480, depth: 26, dmg: 26 } ] },
    lurkling:      { sprite: 'lurkling', speed: 42, dmg: 0, hpMult: 1.0, ai: 'chase', swing: { windup: 0.5, recover: 0.4, dmg: 8, cooldown: 0.9 } },      // a zombie that came out of the water

    // DEATH ITSELF: the Shinigami of old without his mask
    /* THE REAPER floats and never hurries. scythe = he throws it a short way along a lane that shows on the floor, lets it spin there for `hang` s and calls it back; it cuts on the way out and on the way back. reach = how far it flies, lock = the lane stops turning this long before the throw */
    reaperBoss:    { sprite: 'reaper', boss: true, title: 'DEATH',
                     phase2: { at: 0.5, aura: '255,44,60', kind: 'reap', every: 4.5, first: 1.5, windup: 0.95, speed: 760, wait: 1.0, show: 0.7, back: 700, depth: 20, dmg: 25,      // reap: the scythe flies along his own line right out of the picture, is gone for `wait` s, comes back on the line the player is on (shown for the last `show` s) and curves home to his hand
                               alt: { kind: 'whirl', windup: 0.95, time: 3, speed: 205, radius: 118, depth: 38, tick: 0.8, dmg: 16 } },
                     speed: 62, dmg: 0, ai: 'chase', swing: { windup: 0.65, recover: 0.6, dmg: 17, cooldown: 1.2 },
                     abilities: [ { type: 'scythe', interval: [3.6, 5.2], windup: 1.0, lock: 0.45, reach: 340, speed: 640, hang: 0.28, back: 560, depth: 19, dmg: 15 } ] },

    pirate:        { sprite: 'pirate',         speed: 85,  dmg: 0, hpMult: 1.0, ai: 'chase', swing: { windup: 0.6, recover: 0.45, dmg: 13, cooldown: 1.0 } },
    pirateGunner:  { sprite: 'pirate_gunner',  speed: 52,  dmg: 0, hpMult: 0.95, ai: 'ranged', keepDist: 300,      // one shot, and then he has to load again for `reload` s
                     abilities: [ { type: 'shoot', interval: [4.6, 6.2], windup: 0.95, count: 1, spread: 0, speed: 540, dmg: 15, kind: 'lead', reload: 1.9 } ] },
    octopus:       { sprite: 'octopus',        flyer: true, speed: 130, dmg: 0, hpMult: 0.8, ai: 'flyer', height: [92, 100],      // keeps out of reach of everything but attacks in the air and spits ink: slower for a while
                     arrow: { ink: true, keep: 210, range: 520, every: [3.4, 5.2], windup: 0.75, speed: 330, dmg: 9, slow: 0.75, slowT: 2 } },
    toad:          { sprite: 'toad',           speed: 0, dmg: 0, hpMult: 1.0, ai: 'chase', hop: { every: [0.55, 1.1], range: 170, time: 0.5, dmg: 0, stop: 34 }, swing: { windup: 0.5, recover: 0.45, dmg: 12, cooldown: 1.0 },
                     abilities: [ { type: 'grab', tongue: true, interval: [2.6, 4.4], windup: 0.6, range: [90, 330], speed: 430, dmg: 4, pullSpeed: 420, pullTime: 0.7 } ] },
    gspider:       { sprite: 'gspider',        speed: 145, dmg: 0, hpMult: 0.8, ai: 'chase', stop: 110,      // runs in, crouches, leaps; now and then a web instead
                     abilities: [ { type: 'pounce', interval: [1.7, 2.9], windup: 0.45, range: [0, 230], leapTime: 0.42, dmg: 13 }, { type: 'shoot', interval: [5, 8], windup: 0.7, count: 1, spread: 0, speed: 330, dmg: 6, kind: 'webball', min: 0 } ] },
    moth:          { sprite: 'moth',           flyer: true, speed: 95, dmg: 0, hpMult: 0.8, ai: 'flyer', height: [94, 106],      // never touches anybody: one beat of its wings, and a cloud of dust goes along the street. Whoever breathes it cannot move for `numb` s
                     arrow: { dust: true, keep: 175, range: 480, every: [3.4, 5.2], windup: 0.9, speed: 330, life: 1.7, dmg: 0, numb: 1 } },
    witch:         { sprite: 'witch', boss: true, title: 'THE SWAMP WITCH', brain: 'witch',
                     phase2: { at: 0.5, aura: '190,90,255', kind: 'cauldron', every: 7.5, first: 1.2, windup: 1.0, speed: 420, depth: 26, last: 20, dmg: 5,      // over to the right, and along the street with a cauldron of acid. The strip boils for `last` s: dmg every half second
                               alt: { kind: 'hexcast', windup: 1.5, time: 2 } },      // everybody is a frog for `time` s, wherever he stands
                     speed: 105, hpMult: 0.56, dmg: 0, ai: 'chase',
                     abilities: [ { type: 'potion', interval: [2.8, 4.0], windup: 1.05, radius: 66, flasks: { boom: { dmg: 24 }, flame: { dmg: 10, dot: 5, dotT: 3 }, poison: { dmg: 6, dot: 3, dotT: 5, slow: 0.75, slowT: 5 }, freeze: { dmg: 10, slow: 0.5, slowT: 3 }, shock: { dmg: 11, numb: 1 } } },
                                  { type: 'broom', interval: [6.0, 8.5], windup: 1.3, speed: 980, away: 0.7, depth: 23, dmg: 20 } ] },
    spectre:       { sprite: 'spectre',        speed: 62,  dmg: 0, hpMult: 1.0, ai: 'chase', alpha: 0.74, noBody: true, swing: { windup: 0.55, recover: 0.45, dmg: 15, cooldown: 1.0 } },      // noBody: one walks straight through him
    armour:        { sprite: 'armour',         noGrab: true, speed: 34,  dmg: 0, hpMult: 2.4, ai: 'chase', rim: ['80,160,255', 0.16, 3], swing: { windup: 0.95, recover: 0.75, dmg: 30, cooldown: 1.2 } },
    baron:         { sprite: 'baron', boss: true, title: 'THE BETRAYED BARON', rim: ['130,190,255', 0.14, 4],
                     phase2: { at: 0.5, aura: '150,205,255', kind: 'goldwave', every: 4.5, first: 1.0, windup: 1.05, lock: 0.32, count: 3, speed: 760, depth: 20, dmg: 32,      // his sword turns to gold, and one stroke of it runs along the whole street
                               alt: { kind: 'shieldtoss', windup: 0.95, speed: 1530, bounces: 10, dmg: 20 } },      // the shield bounces off the ground, the walls and the top of the picture, always in line with the fighter; the last of `bounces` sends it home
                     speed: 60, dmg: 0, ai: 'chase', swing: { windup: 0.68, recover: 0.55, dmg: 22, cooldown: 1.1 },
                     abilities: [ { type: 'bash', interval: [4.0, 6.0], windup: 0.95, lock: 0.32, speed: 690, depth: 25, dmg: 27 } ] },
    /* THE CREEPY CARNIVAL (v72). mad: an ordinary clown until somebody is `near` px away; then he turns (`time` s) and stays like that until he dies, `speed` x as fast */
    clown:         { sprite: 'clown',          speed: 58,  dmg: 0, hpMult: 1.1, ai: 'chase', mad: { near: 230, time: 0.62, speed: 2.7 }, swing: { windup: 0.42, recover: 0.38, dmg: 13, cooldown: 0.8 } },
    jester:        { sprite: 'jester',         speed: 74,  dmg: 0, hpMult: 0.9, ai: 'ranged', keepDist: 270,
                     abilities: [ { type: 'shoot', interval: [2.7, 4.1], windup: 0.75, count: 1, spread: 0, speed: 440, dmg: 10.5, kind: 'jknife' } ] },
    /* a box that jumps after people. near = when what is inside comes out; bite = its neck shoots out `reach` px (a fifth of the screen); far = when it goes back in and the box jumps on */
    jackbox:       { sprite: 'jackbox',        speed: 118, dmg: 0, hpMult: 1.7, ai: 'chase', box: { near: 165, far: 330, hop: 0.62, open: 0.5, windup: 0.62, reach: 192, depth: 22, dmg: 18, rest: [0.6, 1.1] } },
    doll:          { sprite: 'doll', boss: true, title: 'THE POSSESSED DOLL',
                     phase2: { at: 0.5, aura: '110,255,150', kind: 'armfly', every: 5.2, first: 2.6, windup: 1.0, lock: 0.28, gap: 0.62, speed: 820, back: 900, depth: 20, dmg: 19 },      // both arms leave him, one after the other, and go right across the street; his head and body stay where they are
                     big: { sprite: 'doll2', reach: 250, limb: 0.5, legs: 100, windup: 0.62, dmg: 18, dollturn: 2.3 },      // what he is after half his strength: reach = of his fists, limb = share of the damage that arrives when somebody hits an arm or a leg, legs = how high up his legs reach (whoever stands on the ground hits those)
                     speed: 66, dmg: 0, ai: 'chase', swing: { windup: 0.6, recover: 0.5, dmg: 18, cooldown: 1.0 },
                     abilities: [ { type: 'gas', interval: [3.6, 5.2], windup: 0.8, reach: 480, speed: 640, depth: 30, time: 1.15, dmg: 8, dot: 3, dotT: 4 } ] },
    dollArm:       { sprite: 'dollarm', limb: true, speed: 0, dmg: 0, ai: 'chase' },
    horror:        { sprite: 'horror',         flyer: true, speed: 175, dmg: 13, hpMult: 0.8, ai: 'flyer', slap: { near: 62, low: 74, windup: 0.5, time: 0.42, reach: 84, down: 78, depth: 20 } },      // does not dive: it comes close (near px beside him, low px off the ground), hangs still for `windup` s and slaps

    abyssBoss:     { sprite: 'abyss_boss', boss: true, title: 'THE DROWNED DREAMER',
                     phase2: { at: 0.5, aura: '70,255,200', kind: 'wave', every: 4.5, first: 1.5, windup: 0.8, warn: 1.0, speed: 430, height: 48, dmg: 40,
                               alt: { kind: 'rain', windup: 0.8, time: 5, slow: 0.5 } },
                     speed: 42, dmg: 0, ai: 'chase', swing: { windup: 0.65, recover: 0.55, dmg: 25, cooldown: 1.1 },
                     abilities: [ { type: 'shoot', interval: [3.2, 4.4], windup: 0.75, count: 3, spread: 0.95, speed: 235, dmg: 15, kind: 'abyss', home: 1.5, turn: 2.6 } ] },     // homing energy balls: they steer at the player for `home` seconds, then fade

    hellhound:     { sprite: 'hellhound',      speed: 150, dmg: 0, hpMult: 0.8, ai: 'chase', stop: 120,     // runs in, crouches, then lunges jaws first
                     abilities: [ { type: 'pounce', interval: [1.5, 2.6], windup: 0.45, range: [0, 230], leapTime: 0.42, dmg: 15 } ] },
    imp:           { sprite: 'imp',            flyer: true, speed: 150, dmg: 14, hpMult: 0.9, ai: 'flyer' },     // circles overhead, then dives
    tridentDemon:  { sprite: 'demon_trident',  speed: 40,  dmg: 0, hpMult: 1.2, ai: 'ranged', keepDist: 270,
                     abilities: [ { type: 'shoot', interval: [2.6, 4], windup: 0.7, count: 1, spread: 0, speed: 230, dmg: 14, kind: 'fire' } ] },
    dragonBoss:    { sprite: 'dragon_boss', spriteScale: 1.333, sizeSf: 2.6,   boss: true,
                     phase2: { at: 0.5, aura: '190,90,255', kind: 'pillars', every: 5, first: 1.5, windup: 0.75, time: 5, gap: 0.36, aimed: 0.3, warn: 1.0, radius: 42, depth: 17, dmg: 34,
                               alt: { kind: 'laser', windup: 0.5, rise: 1.1, charge: 0.7, time: 5, fall: 0.8, height: 84, delay: 0.5, speed: 250, radius: 30, tick: 0.8, dmg: 16 } },
                     title: 'THE INFERNAL DRAKE', speed: 44, dmg: 0, ai: 'chase', swing: { windup: 0.7, recover: 0.6, dmg: 27, cooldown: 1.2 },
                     abilities: [ { type: 'shoot', interval: [3.0, 4.2], windup: 0.75, count: 3, spread: 0.26, speed: 240, dmg: 16, kind: 'fire', muzzle: [123, 55], rest: 0.6 },      // on all fours: muzzle = where his mouth is, px ahead of him and off the ground
                                  { type: 'slam',  interval: [7, 9], windup: 0.6, riseTime: 0.35, airTime: 1.05, lockAt: 0.6, fallTime: 0.22, radius: 126, dmg: 45 } ] },

    corruptedGod:  { sprite: 'god', boss: true, title: 'THE FALLEN DEITY', smash: true,
                     phase2: { at: 0.5, aura: '255,44,30', kind: 'fury', every: 4.5, first: 1.2, windup: 0.8, time: 3, gap: 0.27, aimed: 0.3, warn: 1.15, radius: 50, dmg: 30,
                               alt: { kind: 'host', windup: 0.9, count: 5, max: 3, spawn: ['fallenAngel', 'fallenAngelSpear'], fall: 0.6 } },
                     speed: 58, dmg: 0, ai: 'chase', swing: { windup: 0.85, recover: 0.6, dmg: 32, cooldown: 0.8 },
                     abilities: [ { type: 'smite', interval: [4.5, 6.5], windup: 1.4, follow: 0.45, radius: 58, dmg: 36 },
                                  { type: 'hurl',  interval: [6, 8.5],   windup: 1.2, lock: 0.5, speed: 760, dmg: 50 } ] },

    // the God Emperor's grey angels (Jerome's, corrupted): they come down from the sky and fight like his do
    fallenAngel:      { sprite: 'angel_v',       speed: 165, dmg: 0, hpMult: 0.75, ai: 'chase', heavenly: true, swing: { windup: 0.5,  recover: 0.4, dmg: 12, cooldown: 1.3 } },
    fallenAngelArcher: { sprite: 'angel_bow_v',  speed: 120, dmg: 0, hpMult: 0.55, ai: 'flyer', flyer: true, heavenly: true, height: [92, 108],      // stays in the air (height = px above the ground), keeps `keep` px away and shoots every `every` s
                         arrow: { keep: 270, range: 520, every: [2.4, 4.0], windup: 0.8, speed: 370, dmg: 11 } },
    fallenAngelSpear: { sprite: 'angel_spear_v', speed: 150, dmg: 0, hpMult: 0.75, ai: 'chase', heavenly: true, hold: 0.84, swing: { windup: 0.55, recover: 0.4, dmg: 12.5, cooldown: 1.4 } },

    bat:           { sprite: 'bat', flyer: true, speed: 220, dmg: 12, hpMult: 0.01, ai: 'flyer' }      // spawned by vampire boss
  }
};



/* =====================================================================
   JUMP ATTACKS, SPECIAL ATTACKS and DASH ATTACKS
   jumpMelee / jumpRange: used when melee / ranged is pressed while in the air.
   smelee / srange: the SPECIAL MELEE and SPECIAL RANGED ATTACK (block + melee, block + ranged), on the ground. move = which one it is (game.js: MOVES), energy = what it costs. There is no waiting time.
   leapAttack: melee during a dash jump (global.dashJump). One blow straight ahead for damageMult x melee damage. launch = how hard it throws minions into the air (not bosses, nothing that flies), where they can be hit again; x1 = how far it reaches at least.
   dashAttack: melee pressed during a dash. damageMult x melee damage to everything in front of the fighter while he lunges `dist` px in `time` s; duration = the whole move; stun in seconds (not for bosses).
   damageMult is applied on top of the character's normal melee damage; ranged jump attacks use the normal ranged damage per projectile unless a `damage` is given here.
   All of them still scale with the melee / ranged reward upgrades. Angles are measured from straight down (0 = down, 90 = flat forward).
   ===================================================================== */
const _P = window.BALANCE.players;
Object.assign(_P.john, {
  dashAttack: { damageMult: 1.75, dist: 96, time: 0.2, duration: 0.42, depth: 26, knockback: 300 },              // a fencer's lunge, blade first
  leapAttack: { damageMult: 2.1, duration: 0.4, hitAt: 0.34, depth: 30, knockback: 300, launch: 330 },              // a wide cut with the whole flight behind it
  jumpMelee: { rise: { duration: 0.34, hitAt: 0.4, damageMult: 1.5, depth: 32, launch: 500, below: 84 }, damageMult: 2, duration: 0.38, hitAt: 0.44, depth: 34 },     // pressed on the way UP = `rise`, a rising slash that throws whoever it hits into the air (launch = how hard; not bosses; below = how far under his feet the sweep begins, so that it still catches somebody standing on the ground); on the way DOWN = one long cut from over his head to below his feet, in front of him, while he keeps flying the way he was going (airMove: he is not slowed by attacks in the air). damageMult x his melee damage
  jumpRange: { duration: 0.5, fireAt: 0.45, speed: 620 },                                                      // ONE bolt flying flat, costs 1 ammo
  smelee:  { move: 'whirl', energy: 20, duration: 0.66, spins: 3, damageMult: 1.5, radius: 101, depth: 60, knockback: 280, blades: { directions: 6, count: 3 } },     // whirlwind: `spins` fast full turns on the spot, the sword turned to gold, each hitting everything around him once for damageMult x his melee damage; only the last turn throws enemies back. During the sword flurry every turn also throws rows of `count` blades in `directions` directions, following the sword; an enemy takes at most one blade per turn
  srange:  { move: 'goldcut', energy: 30, duration: 0.68, hitAt: 0.5, damageMult: 1.6, reach: 1.15, depth: 30, knockback: 300 }     // the sword turns to gold, one great cut, and it sends out the same row of flying blades as a swing during his Ultimate (special.flurryCount), each as strong as the cut
});
Object.assign(_P.jane, {
  dashAttack: { damageMult: 1.5, dist: 118, time: 0.24, duration: 0.46, depth: 28, knockback: 230, stun: 0.7 },  // slides in under them, boot first: trips whoever it hits
  leapAttack: { damageMult: 1.9, duration: 0.42, hitAt: 0.34, depth: 30, knockback: 280, x1: 62, launch: 330 },              // a flying kick
  jumpMelee: { damageMult: 1.5, duration: 0.4, hitAt: 0.55, reach: 66, depth: 32 },                            // rifle swung down in an arc below her
  jumpRange: { duration: 0.34, fireAt: 0.36, speed: 900 },                                                     // ONE bullet fired flat from the hip of the jump: normal ranged damage, costs 1 ammo
  smelee:  { move: 'polekick', energy: 20, duration: 0.86, plant: 0.16, turns: 2, damageMult: 1.25, radius: 88, depth: 52, knockback: 280, stun: 0.3 },           // the rifle goes into the ground and she swings round it, boots first: `turns` times, each hitting everybody around her once
  srange:  { move: 'grenade', energy: 30, duration: 0.6, fireAt: 0.5, damage: 40, radius: 112, vx: 340, vy: 300, gravity: 900 }           // grenade lobbed in front of her (gravity arc), explodes on the first enemy it touches or the ground
});
Object.assign(_P.jones, {
  dashAttack: { damageMult: 1.75, dist: 90, time: 0.2, duration: 0.42, depth: 30, knockback: 380 },              // a straight punch with the rune gauntlet
  leapAttack: { damageMult: 2.1, duration: 0.42, hitAt: 0.34, depth: 30, knockback: 340, launch: 330 },              // the staff straight ahead, crystal first
  jumpMelee: { damageMult: 1.5, duration: 0.4, hitAt: 0.55, reach: 66, depth: 32 },                            // staff swung down in an arc below him
  jumpRange: { duration: 0.5, fireAt: 0.45, speed: 560, spread: [-22, 0, 22], maxDistance: 420, energy: 5 },              // three energy bolts side by side, flying flat (spread = height offsets)
  smelee:  { move: 'zap', energy: 25, duration: 0.7, hitAt: 0.55, zapTime: 0.5, ticks: 5, damage: 12, radius: 180, depth: 80 },        // staff slam, then blue lightning for zapTime seconds: `ticks` hits of `damage` to everything within the radius
  srange:  { move: 'tornado', energy: 20, duration: 0.82, hitAt: 0.42, range: 320, depth: 46, travel: 0.42, near: { damage: 38, knockback: 1500 }, far: { damage: 15, knockback: 520 }, bossKnockbackFactor: 0.4 },      // a tornado runs `range` px ahead (a third of the screen). near / far = what it does to somebody right in front of him and to somebody at its end, everything between is in proportion
});
Object.assign(_P.jaggy, {
  dashAttack: { damageMult: 2, dist: 120, time: 0.22, duration: 0.4, depth: 30, knockback: 200 },                // a flying pounce, both claws at once. Werewolf: the same, x his claw bonus
  leapAttack: { damageMult: 2.4, duration: 0.34, hitAt: 0.34, depth: 32, knockback: 230, x1: 62, launch: 330 },              // one claw all the way through. Werewolf: the same, x his claw bonus
  jumpMelee: { damageMult: 1.5, duration: 0.3, hitAt: 0.5, reach: 62, depth: 32 },                             // claws raked down in an arc below him (his Command in the air is the normal Command)
  smelee:  { move: 'howl', energy: 25, duration: 0.8, windup: 0.5, radius: 230, range: 480, curve: 1.3, bossKnockbackFactor: 0.4,      // HOWL: for `windup` s he is down on all fours with his throat to the sky, then it reaches every enemy on the map, but what it does falls from `near` (right beside him) to `far` (`range` px away, half the screen, and beyond). curve > 1 = it falls off faster at first. radius only sizes the rings
             near: { damage: 34, knockback: 900, stun: 0.8 }, far: { damage: 1, knockback: 40, stun: 0 } },
  srange:  { move: 'ravage', energy: 20, crouch: 0.12, speed: 1150, high: 74, land: 0.36, range: 430, damageMult: 2.0, radius: 66, depth: 40, knockback: 240, stun: 0.5 }       // he leaps at the closest enemy in front of him, however far away (behind him: up to `range` px away; `speed` px/s, `high` px high) and comes down on it with both hands, and every one of his wolves jumps at it with him. The werewolf: x his claw bonus
});
Object.assign(_P.jerome, {
  dashAttack: { damageMult: 1.6, dist: 104, time: 0.22, duration: 0.46, depth: 30, knockback: 420, stun: 0.4 },    // runs them down behind the raised book
  leapAttack: { damageMult: 2.0, duration: 0.42, hitAt: 0.34, depth: 32, knockback: 340, launch: 330 },              // the book from over his head
  jumpMelee: { damageMult: 1.5, duration: 0.4, hitAt: 0.55, reach: 66, depth: 32 },                              // book swung down in an arc below him
  jumpRange: { duration: 0.46, fireAt: 0.45, speed: 540, energy: 5 },                                            // the same holy bolt, level with the nearest flyer
  smelee:  { move: 'chant', energy: 30, duration: 1.2, startAt: 0.2, pulses: 4, damage: 8, heal: 0.06, radius: 150, depth: 56 },   // CHANT: `pulses` waves of holy light (damage x his damage bonus each) to everything around him, healing him for `heal` of his max health in all. Being knocked down ends it
  srange:  { move: 'holybeam', energy: 50, duration: 1.1, fireAt: 0.58, pose: 0.95, damage: 10, stun: 2, time: 0.42, depth: 20, height: 44 }   // HOLY BEAM: little damage, but everybody in its line, right to the edge of the screen, is dazed for `stun` s (bosses too) and marked. pose = seconds his movement takes; he holds the end of it until the beam is over
});
Object.assign(_P.juno, {
  dashAttack: { damageMult: 2.9, dist: 128, time: 0.2, duration: 0.38, depth: 30, knockback: 220 },              // one long cut as she runs past them (x her small melee damage)
  leapAttack: { damageMult: 3.3, duration: 0.32, hitAt: 0.34, depth: 32, knockback: 240, launch: 330 },              // head first past them with one long cut (x her small melee damage)
  jumpMelee: { damageMult: 2.4, duration: 0.26, hitAt: 0.5, reach: 62, depth: 32 },                            // a quick cut down in front of her
  jumpRange: { duration: 0.32, fireAt: 0.35, speed: 760 },                                                     // one shuriken, level with the nearest flyer, costs 1
  smelee:  { move: 'kunai', energy: 10, duration: 0.42, fireAt: 0.5, speed: 820, distance: 434, damage: 26, depth: 18 },   // THROWS THE KUNAI: falls in an arc and lands after `distance` (half the screen), cutting everyone it passes once
  srange:  { move: 'dart', energy: 20, ammo: 1, duration: 0.56, fireAt: 0.5, speed: 1200, damage: 6, poison: { time: 10, dps: 5, slow: 0.25, weak: 0.25 } },   // a needle out of a blowpipe: level, fast, one enemy. Poison for `time` s: dps x her damage bonus a second, `slow` slower on his feet, and everything Juno does to him does `weak` more damage. A second needle only starts the time anew
  blink:   { duration: 0.4, hitAt: 0.28, damageMult: 3, radius: 104, depth: 52, knockback: 260, stun: 0.3, invulnerable: 0.4 }     // melee while the kunai is out: she appears where it is and cuts everyone around her (x her melee damage)
});
Object.assign(_P.jragon, {
  dashAttack: { damageMult: 1.4, dist: 130, time: 0.26, duration: 0.56, depth: 38, knockback: 520, stun: 0.4 },  // shoulder charge, burning from horns to boots: ploughs through a crowd and sets it on fire
  leapAttack: { damageMult: 1.8, duration: 0.48, hitAt: 0.34, depth: 38, knockback: 420, launch: 330 },              // the burning axe in both hands, sets them on fire
  jumpMelee: { damageMult: 1.5, duration: 0.45, hitAt: 0.55, reach: 84, depth: 38 },                           // axe swung down in a big arc below him
  jumpRange: { duration: 0.55, fireAt: 0.45, damage: 24, speed: 380, splash: 46, energy: 10 },                             // a fireball thrown flat; explodes on contact
  smelee:  { move: 'firespin', energy: 20, duration: 0.64, hitAt: 0.42, damageMult: 1.7, radius: 112, depth: 60, knockback: 460, stun: 0.3, burn: 1 },   // the axe catches fire and goes once round: damage, a hard push and `burn` stacks of fire for everybody around him
  srange:  { move: 'flame', energy: 50, duration: 3, fireAt: 0.1, dps: 12, tick: 0.5, length: 270, depth: 34, mouth: [42, 21], leaveHold: 1, angle: 10, steer: 4 }   // FLAMETHROWER: breathes fire for up to `duration` s (left or right held for `leaveHold` s stops it early; up and down turn the jet by up to `angle` degrees, `steer` = how quickly: 4 = a quarter of a second); every enemy in the cone takes dps (x his damage bonus) per second, in one hit every `tick` s, and each hit adds a stack of fire
});
Object.assign(_P.jracula, {
  dashAttack: { damageMult: 1.75, dist: 122, time: 0.2, duration: 0.42, depth: 30, knockback: 240 },             // swoops in low with both claws. Costs and scales like his other claw attacks
  leapAttack: { damageMult: 2.0, duration: 0.38, hitAt: 0.34, depth: 32, knockback: 260, launch: 330 },              // both claws out of the open coat. Costs and scales like his other claw attacks
  jumpMelee: { damageMult: 1.5, duration: 0.36, hitAt: 0.5, x1: 64, depth: 32 },                               // claws raked down in front of him
  jumpRange: { duration: 0.42, fireAt: 0.45, speed: 520 },                                                     // the same bat, level with the nearest flyer, for the same price
  smelee:  { move: 'burst', energy: 25, duration: 0.86, out: [0.16, 0.58], hits: [0.26, 0.50], damage: 18, radius: 116, depth: 56, knockback: 250, bats: 14 },   // he bursts into bats that tear through everybody close by, once on the way out and once on the way back, and is himself again where he stood. While he is bats nothing can hit him. Always the same damage, whatever his thirst
  srange:  { move: 'drain', energy: 25, duration: 60, reachAfter: 0.16, range: 460, depth: 130, pullSpeed: 520, gap: 38, dps: 40, tick: 0.25, heal: 0.7, hpCost: 0.03, stun: 0.6 }   // BLOOD DRAIN, for as long as the button is held: drags the nearest minion in front of him over (within `range` px and `depth` px up or down the screen, never a boss) and drinks from it. dps x his damage bonus; `heal` = share of that he gets back as health, energy and hpCost (a share of the health he has left) are paid when he catches somebody
});
Object.assign(_P.jacques, {
  dashAttack: { damageMult: 2.1, dist: 118, time: 0.2, duration: 0.42, depth: 26, knockback: 280 },              // a long lunge, point first
  leapAttack: { damageMult: 2.4, duration: 0.38, hitAt: 0.34, depth: 26, knockback: 280, launch: 330 },              // a fleche: nothing but the point
  jumpMelee: { damageMult: 1.7, duration: 0.32, hitAt: 0.45, reach: 78, depth: 28 },                           // a thrust down in front of him
  jumpRange: { fireAt: 0.3 },                                                                                  // the same anchor, thrown from the air
  smelee:  { move: 'anchorswing', energy: 15, duration: 0.82, from: 0.24, to: 0.72, damage: 34, radius: 146, depth: 60, knockback: 420 },      // the anchor goes round in front of him on its rope, from one side to the other (from / to = when, as a share of duration)
  srange:  { move: 'anchorhook', energy: 20, fireAt: 0.42, speed: 940, distance: 720, damage: 12, hang: 0.18, back: 1100, pullSpeed: 1050, width: 28, depth: 20, gap: 58, stab: { damage: 74, knockback: 260, stun: 0.4 } }      // three quarters of the screen. The first minion it meets is hauled back to him and run through (stab). A boss is only hit
});
Object.assign(_P.jasper, {
  dashAttack: { damageMult: 2, dist: 104, time: 0.21, duration: 0.44, depth: 28, knockback: 280 },               // the clipboard held out in front of him with both hands
  leapAttack: { damageMult: 2.3, duration: 0.4, hitAt: 0.34, depth: 30, knockback: 300, launch: 330 },              // the clipboard, with a run-up
  jumpMelee: { damageMult: 1.6, duration: 0.38, hitAt: 0.48, reach: 66, depth: 32 },
  jumpRange: { duration: 0.42, fireAt: 0.44, energy: 5 },                                                        // the same, level with the nearest flyer
  smelee:  { move: 'bang', energy: 20, duration: 1.2, hitAt: 0.27, safe: 0.8, free: 1, damage: 62, radius: 138, depth: 62, knockback: 440, stun: 0.4 },      // his beaker blows up in his face, and in everybody else's. safe = how long nothing can hurt him, free = when he can move again (all in seconds from the start)
  srange:  { move: 'flask', energy: 10, duration: 0.5, fireAt: 0.5, vx: 420, vy: 235, gravity: 950 }             // a flask in a flat arc: it hits whoever stands in its way, and comes down after a third of the screen. What it does: see `flasks`
});
Object.assign(_P.jackson, {
  dashAttack: { damageMult: 1.9, dist: 112, time: 0.21, duration: 0.43, depth: 28, knockback: 260 },             // the hoe, straight ahead
  leapAttack: { damageMult: 2.2, duration: 0.42, hitAt: 0.34, depth: 32, knockback: 300, launch: 330 },              // the hoe in one great arc
  jumpMelee: { damageMult: 1.6, duration: 0.36, hitAt: 0.48, reach: 84, depth: 32 },
  jumpRange: { duration: 0.38, fireAt: 0.46, damageMult: 1.4 },                                                  // one lash, level with the nearest flyer
  smelee:  { move: 'lashes', energy: 20, duration: 0.95, from: 0.1, to: 0.9, hits: 5, damage: 16, radius: 158, depth: 62, knockback: 300 },      // the lasso goes round him twice: `hits` lashes to everybody within reach, the last one throws them back
  srange:  { move: 'lasso', energy: 20, twirl: 0.3, speed: 1250, distance: 320, damage: 24, depth: 24, back: 1150, gap: 62, stun: 0.75 }      // a third of the screen. The first minion the loop falls on is hauled in to `gap` px in front of him and stands there dazed for `stun` s. A boss is only hit
});
Object.assign(_P.jupiter, {
  dashAttack: { damageMult: 1.7, dist: 112, time: 0.22, duration: 0.46, depth: 30, knockback: 360, stun: 0.5 },   // both fists first
  leapAttack: { damageMult: 2.0, duration: 0.42, hitAt: 0.34, depth: 32, knockback: 360, x1: 68, launch: 330, stun: 0.5 },              // one fist and the storm behind it; stun = he paralyses
  jumpMelee: { damageMult: 1.6, duration: 0.38, hitAt: 0.5, reach: 70, depth: 32 },                             // a fist straight down
  jumpRange: { duration: 0.5, fireAt: 0.5, speed: 780, energy: 10 },                                            // the same bolt, level with the nearest flyer
  smelee:  { move: 'strike', energy: 50, duration: 0.78, hitAt: 0.5, damage: 110, radius: 132, depth: 58, knockback: 560, stun: 0.5 },      // lightning comes down on himself
  srange:  { move: 'joltbeam', energy: 50, duration: 0.86, hitAt: 0.42, time: 0.36, damage: 60, stun: 1, depth: 24, height: 46 }      // out of both hands to the edge of the picture, all at once
});
/* JRACULA AND THE WEREWOLF: at 99% bloodthirst he deals the same damage per blow, strikes as often and moves as fast as Jaggy does as a werewolf. Change the werewolf and Jracula follows. */
(() => { const w = _P.jaggy, s = w.special, v = _P.jracula, T = v.thirst; T.claw[1] = w.melee.damage * s.damageMult / v.melee.damage; T.attack[1] = v.melee.duration / (w.melee.duration / s.attackSpeedMult); T.move[1] = w.moveSpeed * s.moveMult / v.moveSpeed; })();
