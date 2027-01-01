/* SKILLS: every Fighter has a tree of his own with ten skills in four rows. After the boss of each of the first four stages he chooses one skill of the next row.
   Nothing stacks. Which skills of a row are open depends on the one before (BALANCE.skillTree). All numbers of a skill stand next to its text: change both together.
   Damage that says "scales" in the game is multiplied by his damage bonus. id = the name of the skill in the code and of its icon. */
(function () {
'use strict';
const B = window.BALANCE;
// the picture of the tree: the rows from top to bottom, and where the lines lead
B.skillTree = {
  rows: [['1A', '1B'], ['2A', '2B', '2C'], ['3A', '3B'], ['4A', '4B', '4C']],
  links: { '1A': ['2A', '2B'], '1B': ['2B', '2C'], '2A': ['3A'], '2B': ['3A', '3B'], '2C': ['3B'], '3A': ['4A', '4B'], '3B': ['4B', '4C'] }
};
B.skills = {
  john: {
    '1A': { id: 'blade', name: 'Art of the Blade', desc: 'Melee attacks do 20% more damage and are 15% faster.', dmg: .2, speed: .15 },
    '1B': { id: 'mastery', name: 'Crossbow Mastery', desc: 'Bolts do 100% more damage and pierce 1 more Frighter. Every melee kill gives 2 bolts back.', dmg: 1, pierce: 1, back: 2 },
    '2A': { id: 'riposte', name: 'Riposte', desc: 'After a successful block the next sword attack does triple damage. Ready again 2 seconds after that attack.', mult: 3, wait: 2 },
    '2B': { id: 'skyward', name: 'Skyward', desc: 'Jump attacks do 50% more damage. Hitting with one lets John jump once more in mid-air.', dmg: .5 },
    '2C': { id: 'quickload', name: 'Quick Reload', desc: 'Shoots 40% faster and carries 5 more bolts.', speed: .4, ammo: 5 },
    '3A': { id: 'shockwave', name: 'Shockwave', desc: 'The third sword slash and the downward slash in the air send a wave along the ground.', dmg: 1, dist: 300, depth: 26, speed: 620 },      // dmg = x a sword slash
    '3B': { id: 'tripleshot', name: 'Triple Shot', desc: 'Every third shot fires three bolts for the price of one. In the air every shot does.', every: 3, gap: 20 },
    '4A': { id: 'goldensword', name: 'Golden Sword', desc: 'Every sword slash sends out a flying blade, all the time. The Ultimate sends out more of them.', dmg: .5, more: 2 },      // dmg = x the slash. more = blades per slash during the Ultimate, on top
    '4B': { id: 'fallingstar', name: 'Falling Star', desc: 'The downward slash in the air crashes into the ground, hurting and stunning everyone around. Frighters in the air take 50% more damage.', damage: 60, radius: 120, depth: 52, stun: 1.2, air: .5 },
    '4C': { id: 'explobolts', name: 'Explosive Bolts', desc: 'Every bolt explodes when it hits. John gets 1 bolt back every 2 seconds.', dmg: .6, radius: 70, every: 2 }      // dmg = x the bolt
  },
  jane: {
    '1A': { id: 'pointblank', name: 'Point Blank', desc: 'Bullets do up to 50% more damage the closer the target is. Every melee attack that hits gives 1 bullet back.', max: .5, near: 90, far: 420, back: 1 },      // near = the full bonus up to this distance (px), none from `far` on
    '1B': { id: 'ricochet', name: 'Ricochet Bullet', desc: 'Every 4th bullet bounces and hits a second Frighter nearby.', every: 4, range: 300, depth: 110 },
    '2A': { id: 'steelboots', name: 'Steel Boots', desc: 'Melee attacks do 25% more damage. Slide and Spinning Kick stun 1 second longer.', dmg: .25, stun: 1 },
    '2B': { id: 'heavynades', name: 'Heavy Grenades', desc: 'Grenade blasts are 30% bigger and grenades cost 10 less energy.', wide: .3, less: 10 },
    '2C': { id: 'extmag', name: 'Extended Magazine', desc: 'Carries 25 more bullets and shoots 20% faster.', ammo: 25, speed: .2 },
    '3A': { id: 'boomstick', name: 'Boomstick', desc: 'The third swing of the rifle sets off an explosion in front of Jane.', damage: 40, radius: 80 },
    '3B': { id: 'demolition', name: 'Demolition Expert', desc: 'Every 10th bullet that hits explodes and hurts everyone close by.', every: 10, damage: 45, radius: 85 },
    '4A': { id: 'shocktrooper', name: 'Shock Trooper', desc: 'Every melee hit also fires a free bullet through the Frighter.', dmg: 1, pierce: 2 },
    '4B': { id: 'carpetbomb', name: 'Carpet Bombing', desc: 'Throws three grenades at once, and they leave fire behind.', gap: 70, life: 4, dps: 14, radius: 70, depth: 26 },
    '4C': { id: 'bulletstorm', name: 'Bullet Storm', desc: 'The longer Jane keeps firing the faster she shoots, up to twice as fast. Golden Gun lasts 4 seconds longer.', max: 1, ramp: 3, time: 4 }      // ramp = seconds of firing until the full speed
  },
  jones: {
    '1A': { id: 'battlemage', name: 'Battle Mage', desc: 'For 8 seconds after a spell or Special attack the staff hits 30% harder and every hit gives 1 more energy.', time: 8, dmg: .3, energy: 1 },
    '1B': { id: 'clear', name: 'Clear Mind', desc: 'Regains 3 more energy every second.', regen: 3 },
    '2A': { id: 'runedstaff', name: 'Runed Staff', desc: 'The third strike of the staff fires three free energy bolts.', n: 3, gap: 18 },
    '2B': { id: 'stormgaunt', name: 'Storm Gauntlet', desc: 'Lightning and Tornado do 40% more damage and cost 5 less energy.', dmg: .4, less: 5 },
    '2C': { id: 'weaver', name: 'Weaver of Elements', desc: 'A spell is 40% stronger if it is not the same as the one before.', more: .4 },
    '3A': { id: 'chargedstaff', name: 'Charged Staff', desc: 'After a Special attack the next 5 hits with the staff also shock everyone nearby.', hits: 5, damage: 16, radius: 110, depth: 46, stun: .5 },
    '3B': { id: 'overflow', name: 'Overflow', desc: 'A spell makes the next Special attack free. A Special attack makes the next spell 20 energy cheaper.', less: 20 },
    '4A': { id: 'runeblade', name: 'Runeblade', desc: 'Spell Sword lasts twice as long and reaches 3 times as far instead of twice.', time: 2, reach: 1.5 },      // reach = x the reach of the Spell Sword
    '4B': { id: 'stormeye', name: 'Eye of the Storm', desc: 'The Tornado stays for 3 seconds, pulls Frighter minions in and strikes them with lightning.', time: 3, pull: 200, every: .5, damage: 16, radius: 170, depth: 64 },
    '4C': { id: 'archmage', name: 'Archmage', desc: 'Every spell is cast a second time at half strength.', dmg: .5, wait: .7 }
  },
  jaggy: {
    '1A': { id: 'sharpclaws', name: 'Sharp Claws', desc: 'Claws do 15% more damage, and max health is 10% higher.', dmg: .15, hp: .1 },
    '1B': { id: 'wolf', name: 'Wolf Pack', desc: 'One more wolf joins the pack, and all of them bite 20% harder.', n: 1, bite: .2 },
    '2A': { id: 'lonewolf', name: 'Lone Wolf', desc: 'The wolf leaves for good. 30% more damage, 15% more health, and Command becomes Jaggy\u2019s own leap.', dmg: .3, hp: .15, leap: .5, wait: 2 },      // leap = damage of the leap, x Ravage. wait = seconds until the next
    '2B': { id: 'fullmoon', name: 'Full Moon', desc: 'Every kill as a Werewolf makes the transformation last 1 second longer, up to 12 seconds in all.', time: 1, max: 12 },
    '2C': { id: 'packleader', name: 'Pack Leader', desc: 'Command sends every wolf at once.' },
    '3A': { id: 'savageleap', name: 'Savage Leap', desc: 'Pounce, Ravage and the leap of the Lone Wolf do 50% more damage. Every kill with them gives 10 energy.', dmg: .5, energy: 10 },
    '3B': { id: 'callwild', name: 'Call of the Wild', desc: 'Howl makes Jaggy and the wolves 30% stronger for 8 seconds.', dmg: .3, time: 8 },
    '4A': { id: 'ripntear', name: 'Rip and Tear', desc: 'Claws leave bleeding wounds that add up. The last attack of the combo tears them all open at once, on bosses too.', dps: 3, time: 6, max: 8, burst: 14 },      // burst = damage for every wound that is torn open
    '4B': { id: 'alpha', name: 'Alpha', desc: 'While Jaggy is a Werewolf the wolves grow huge and bite twice as hard. A Lone Wolf has 40% stronger claws as a Werewolf instead.', bite: 2, size: 1.5, lone: .4 },
    '4C': { id: 'endlesspack', name: 'Endless Pack', desc: 'Two more wolves. Frighter minions they kill have a 50% chance to come back as ghost wolves for 10 seconds.', n: 2, chance: .5, life: 10, max: 3, bite: .8 }
  },
  jerome: {
    '1A': { id: 'judgement', name: 'Mark of Judgement', desc: 'The first hit with the book on a marked Frighter also causes a holy explosion.', damage: 40, radius: 95, depth: 48, knockback: 170 },
    '1B': { id: 'guidinglight', name: 'Guiding Light', desc: 'Holy bolts do 60% more damage and pierce 1 more Frighter.', dmg: .6, pierce: 1 },
    '2A': { id: 'heavyscript', name: 'Heavy Scripture', desc: 'The book does 40% more damage to marked Frighters.', dmg: .4 },
    '2B': { id: 'restore', name: 'Restorative Mastery', desc: 'Everything that heals Jerome heals 50% more.', heal: .5 },
    '2C': { id: 'radiance', name: 'Radiance', desc: 'Holy Beam does triple damage and costs 15 less energy.', mult: 3, less: 15 },
    '3A': { id: 'absolution', name: 'Absolution', desc: 'Killing a marked Frighter with the book marks the two nearest ones.', n: 2, range: 360 },
    '3B': { id: 'guardangel', name: 'Guardian Angel', desc: 'One angel always fights beside Jerome. Each of its hits heals 2 health.', heal: 2 },
    '4A': { id: 'lastjudge', name: 'Last Judgement', desc: 'The third swing of the book strikes every marked Frighter on the screen.', damage: 50 },
    '4B': { id: 'grace', name: 'Overflowing Grace', desc: 'Healing above full health becomes a shield of up to 40. Whenever Jerome heals, Frighters nearby are hurt.', max: 40, hurt: 2, radius: 130, depth: 56, every: .5 },      // hurt = damage for every point healed
    '4C': { id: 'heavenhost', name: 'Heavenly Host', desc: 'Three more angels come with the Ultimate, it lasts 5 seconds longer, and their hits mark.', n: 3, time: 5 }
  },
  juno: {
    '1A': { id: 'crit', name: 'Deadly Precision', desc: 'All attacks have a 15% chance to land a critical hit for double damage.', chance: .15, mult: 2 },
    '1B': { id: 'bounceknife', name: 'Bouncing Blades', desc: 'Shuriken and Blow darts bounce on to 1 more Frighter.', bounces: 1, range: 300, depth: 110 },
    '2A': { id: 'quickhands', name: 'Quick Hands', desc: 'The melee combo is 20% faster, and its last attack always does double damage.', speed: .2, mult: 2 },
    '2B': { id: 'shadowdance', name: 'Shadow Dance', desc: 'Jumping to the kunai hides Juno for 1.5 seconds, and the next attack does 150% more damage.', time: 1.5, dmg: 1.5 },
    '2C': { id: 'pockets', name: 'Hidden Pockets', desc: 'Carries 5 more shuriken, and Blow dart uses none.', ammo: 5 },
    '3A': { id: 'backstab', name: 'Backstab', desc: 'Attacks from behind or while unseen do 60% more damage.', dmg: .6 },
    '3B': { id: 'steelring', name: 'Ring of Steel', desc: 'Jumping to the kunai throws shuriken in all directions for free.', n: 8 },
    '4A': { id: 'thousandcuts', name: 'Thousand Cuts', desc: 'The last attack of the combo hits everyone around Juno three times.', hits: 3, radius: 125, depth: 50, gap: .09 },
    '4B': { id: 'onenight', name: 'One with the Night', desc: 'Kunai throws are free. Jumping to the kunai hides Juno for 3 seconds, every kill while hidden adds 1, up to 6 in all. Then 4 seconds until it works again.', time: 3, kill: 1, max: 6, wait: 4 },
    '4C': { id: 'bladerain', name: 'Rain of Blades', desc: 'Throws three shuriken for the price of one, and they poison.', n: 3, gap: 20, dps: 4, time: 4 }
  },
  jragon: {
    '1A': { id: 'moltenedge', name: 'Molten Edge', desc: 'Every hit with the axe sets Frighters on fire.' },
    '1B': { id: 'greatfire', name: 'Greater Fireball', desc: 'Fireballs explode 40% wider and cost 3 less energy.', wide: .4, less: 3 },
    '2A': { id: 'scales', name: 'Dragon Scales', desc: 'Takes 10% less damage, and Frighters that land a melee attack catch fire for 2 seconds.', reduce: .1, stacks: 1, burn: 2 },
    '2B': { id: 'hellfire', name: 'Hellfire', desc: 'Burning Frighters burn 1 second longer and take 3 more damage per second.', time: 1, dps: 3 },
    '2C': { id: 'moltencore', name: 'Molten Core', desc: 'Fireballs leave a burning pool on the ground for 3 seconds.', life: 3, dps: 18, radius: 70, depth: 26 },
    '3A': { id: 'stoke', name: 'Stoke the Flames', desc: 'The axe does 10% more damage for every stack of fire on the target, up to 50%.', step: .1, max: .5 },
    '3B': { id: 'wildfire', name: 'Wildfire', desc: 'Burning Frighter minions explode when they die and set others on fire.', damage: 30, radius: 95, depth: 46 },
    '4A': { id: 'earthsplit', name: 'Earthsplitter', desc: 'The third swing of the axe tears open a line of lava ahead.', n: 4, gap: 74, life: 3, dps: 22, radius: 42, depth: 26 },
    '4B': { id: 'eternal', name: 'Eternal Flame', desc: 'Frighter minions burn until they die. Bosses burn twice as long.', boss: 2 },
    '4C': { id: 'dragonbreath', name: 'Dragon\u2019s Breath', desc: 'Throws three fireballs at once, and Flamethrower costs half.', n: 3, gap: 34, cost: .5 }
  },
  jracula: {
    '1A': { id: 'taste', name: 'Taste for Blood', desc: 'Bloodthirst also grows with every Frighter on the screen, as if 5 more health were lost for each.', hp: 5 },
    '1B': { id: 'hungrybats', name: 'Hungry Bats', desc: 'The bat of the ranged attack does 30% more damage and heals 2 health when it bites.', dmg: .3, heal: 2 },
    '2A': { id: 'nothinglose', name: 'Nothing to Lose', desc: 'Below half health, claws cost no health and Jracula takes 20% less damage.', below: .5, reduce: .2 },
    '2B': { id: 'bloodpact', name: 'Blood Pact', desc: 'Draining a Frighter to death gives 50% more damage for 10 seconds.', dmg: .5, time: 10 },
    '2C': { id: 'twinbats', name: 'Twin Bats', desc: 'The ranged attack sends two bats.', gap: 26 },
    '3A': { id: 'bloodfeast', name: 'Blood Feast', desc: 'A kill with the claws makes the next Drain free. A Drain makes the claws 20% faster for 8 seconds.', speed: .2, time: 8 },
    '3B': { id: 'vthrall', name: 'Vampire Thrall', desc: 'Frighter minions Jracula kills have a 20% chance to rise and fight for 5 seconds. Drained ones always do.', chance: .2, life: 5, damage: 40, max: 4 },
    '4A': { id: 'undying', name: 'Undying Thirst', desc: 'Once per stage Jracula survives a deadly blow and is untouchable for 4 seconds, at full Bloodthirst.', time: 4 },
    '4B': { id: 'bloodlord', name: 'Blood Lord', desc: 'Drain pulls in three Frighter minions at once and drinks from all of them.', n: 2, range: 260, depth: 90 },      // n = how many besides the first
    '4C': { id: 'lordbats', name: 'Lord of Bats', desc: 'Three bats always circle Jracula and attack by themselves.', n: 3, every: 1.6, dmg: .5 }
  },
  jacques: {
    '1A': { id: 'duellist', name: 'Duellist', desc: 'Every rapier hit in a row on the same Frighter does 5% more damage than the one before, up to 50%.', step: .05, max: .5 },
    '1B': { id: 'anchor2', name: 'Another Anchor', desc: 'One more anchor flies with every anchor attack, for 40% of the damage.', n: 1, dmg: .4, gap: 24 },
    '2A': { id: 'footwork', name: 'Footwork', desc: 'The rapier is 20% faster, and the lunge out of a dash does double damage.', speed: .2, mult: 2 },
    '2B': { id: 'reelin', name: 'Reel Them In', desc: 'The hook catches 2 more Frighter minions and costs 10 less energy.', n: 2, less: 10 },
    '2C': { id: 'deadweight', name: 'Dead Weight', desc: 'The anchor slows whoever it hits by 75% for 1 second, bosses by 40%.', slow: .75, boss: .4, time: 1 },
    '3A': { id: 'opening', name: 'Opening', desc: 'The rapier does 40% more damage to anyone hit by a lunge or the anchor in the last 3 seconds.', dmg: .4, time: 3 },
    '3B': { id: 'undertow', name: 'Undertow', desc: 'The returning anchor drags Frighter minions along.', stun: .5 },
    '4A': { id: 'masterthrust', name: 'Master\u2019s Thrust', desc: 'The fourth blow of the rapier pierces everyone in a long line for triple damage.', mult: 3, reach: 260 },
    '4B': { id: 'keelhaul', name: 'Keelhaul', desc: 'The hook catches every Frighter minion in its line and runs them all through.', n: 20 },
    '4C': { id: 'unmoored', name: 'Unmoored', desc: 'A cursed anchor always floats beside Jacques and strikes by itself, and he can still throw his own.', dmg: .5 }
  },
  jasper: {
    '1A': { id: 'volatile', name: 'Volatile Mixture', desc: 'All explosions are 30% bigger and do 30% more damage.', wide: .3, dmg: .3 },
    '1B': { id: 'stocktake', name: 'Lab Stocktake', desc: 'Every throw is followed by another random one for 40% of the damage.', dmg: .4 },
    '2A': { id: 'goggles', name: 'Safety Goggles', desc: 'The beaker costs 5 less energy, and Jasper takes 30% less damage for 6 seconds after it.', less: 5, reduce: .3, time: 6 },
    '2B': { id: 'lasting', name: 'Lasting Reactions', desc: 'Fire, poison, cold and paralysis from flasks last 50% longer.', more: .5 },
    '2C': { id: 'rushed', name: 'Rushed Experiment', desc: 'Throws lab equipment and flasks 30% faster.', speed: .3 },
    '3A': { id: 'chainreact', name: 'Chain Reaction', desc: 'Explosions and flasks do 40% more damage to Frighters that are burning, poisoned, frozen or paralysed.', dmg: .4 },
    '3B': { id: 'contaminated', name: 'Contaminated', desc: 'Lab equipment has a 25% chance to have the effect of a random flask.', chance: .25 },
    '4A': { id: 'critmass', name: 'Critical Mass', desc: 'The beaker explodes three times, each time bigger.', n: 3, grow: .3, gap: .35 },
    '4B': { id: 'formula', name: 'Perfect Formula', desc: 'Every flask has two effects at once.' },
    '4C': { id: 'clearshelf', name: 'Clear the Shelves', desc: 'Throws three things at once.', n: 3, gap: 26 }
  },
  jackson: {
    '1A': { id: 'sharphoe', name: 'Sharpened Hoe', desc: 'The hoe does 20% more damage and swings 20% wider.', dmg: .2, wide: .2 },
    '1B': { id: 'longrope', name: 'Long Rope', desc: 'The lasso does 25% more damage and reaches 25% further.', dmg: .25, reach: .25 },
    '2A': { id: 'groundbreak', name: 'Groundbreaker', desc: 'The fourth blow of the hoe knocks down all Frighter minions nearby.', radius: 130, depth: 54, lift: 260 },
    '2B': { id: 'chain', name: 'Harvest Rhythm', desc: 'From the 4th hit in a row on, every hit does 4% more damage than the one before.', from: 4, step: .04 },
    '2C': { id: 'hogtie', name: 'Hogtie', desc: 'Every lasso hit has a 10% chance to tie up a Frighter minion for good.', chance: .1 },
    '3A': { id: 'reap', name: 'Reap', desc: 'Every 5th hit in a row is a full circle with the hoe for double damage.', every: 5, mult: 2, radius: 125, depth: 52 },
    '3B': { id: 'crackwhip', name: 'Crack the Whip', desc: 'From the 4th hit in a row on, hits with the lasso stun for 1 second.', from: 4, stun: 1 },
    '4A': { id: 'grimharvest', name: 'Grim Harvest', desc: 'The hoe kills Frighter minions below 30% health at once. Bosses below 30% take 50% more damage from it.', below: .3, boss: .5 },
    '4B': { id: 'endlessharv', name: 'Endless Harvest', desc: 'Hits in a row may be twice as far apart, and every 10th sets off a free Whirling lasso.', gap: 2, every: 10 },
    '4C': { id: 'borntoride', name: 'Born to Ride', desc: 'The horse stays 5 seconds longer and tramples whoever it runs into, for 200% of the melee damage.', time: 5, dmg: 2, reach: 44, depth: 24, again: .7 }      // again = seconds until it can trample the same one once more
  },
  jupiter: {
    '1A': { id: 'stormfists', name: 'Storm Fists', desc: 'Every hit with the fists sparks over to 1 more Frighter for 30% of the damage.', dmg: .3, range: 200, depth: 80 },
    '1B': { id: 'chainbolt', name: 'Chain Lightning', desc: 'Lightning bolts jump on to 1 more Frighter for 75% of the damage.', jumps: 1, dmg: .75, range: 260, depth: 100 },
    '2A': { id: 'thunderstep', name: 'Thunder Step', desc: 'Dashes do triple damage, and the next punch after one does double damage.', dash: 3, mult: 2, time: 3 },
    '2B': { id: 'shock', name: 'Lingering Shock', desc: 'Frighter minions stay paralysed 1 second longer.', time: 1 },
    '2C': { id: 'conductor', name: 'Conductor', desc: 'Lightning bolts do 20% more damage and cost 4 less energy.', dmg: .2, less: 4 },
    '3A': { id: 'discharge', name: 'Static Discharge', desc: 'Every 5 seconds an electrical field hurts everyone nearby and stuns Frighter minions for 1 second.', every: 5, damage: 10, stun: 1, radius: 130, depth: 60 },
    '3B': { id: 'overload', name: 'Overload', desc: 'Paralysed Frighters take 40% more damage.', dmg: .4 },
    '4A': { id: 'heavenfists', name: 'Fists of Heaven', desc: 'Every punch paralyses for half a second, and the third calls down lightning.', stun: .5, damage: 45 },
    '4B': { id: 'stormheart', name: 'Heart of the Storm', desc: 'Paralysis spreads to everyone close by and hurts again when it ends.', radius: 110, depth: 50, damage: 25 },
    '4C': { id: 'wrathless', name: 'Wrath Unbound', desc: 'Every third lightning bolt is a free Lightning beam.', every: 3 }
  }
};
// the same by id: B.skillOf.blade = { at: '1A', who: 'john', ... }
B.skillOf = {};
for (const who in B.skills) for (const at in B.skills[who]) { const s = B.skills[who][at]; s.at = at; s.who = who; B.skillOf[s.id] = s; }
})();
