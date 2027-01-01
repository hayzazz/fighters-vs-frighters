/* FIGHTERS VS FRIGHTERS - the list of each fighter's moves, as the pause and practice menus show it.
   moves: [button, name, text]. Buttons: melee, range, smelee and srange (the Special attacks: melee or ranged while blocking), ult, air (melee in the air), dash (melee during a dash), block, getup, '' = no button of its own.
   What everybody can do in the same way (block, recovery attack) stands once in `all` and is shown under every list.
   Numbers come from js/balance.js, so they stay right when that changes. Keep the texts short: two lines each, or the list no longer fits next to the fighters. */
(function () {
  const P = window.BALANCE.players, pc = v => Math.round(v * 100) + '%', F = window.BALANCE.fire, s = v => v + ' s', G = window.BALANCE.global, en = (id, k) => ` ${P[id][k].energy} energy.`;
  window.GUIDE_ALL = [
    ['block', 'Block', `Takes ${pc(G.block.reduce)} less from the front.`],
    ['dashbtn', 'Dash', 'In any direction. Nothing can hit you meanwhile.'],
    ['leap', 'Dash jump', 'A long, low leap. Melee on the way: a flying attack that lifts them off their feet.'],
    ['grab', 'Grab', 'Up close, then melee for a knee or a direction to throw.'],
    ['getup', 'Recovery attack', 'On the ground: up with two blows.']
  ];
  window.GUIDE = {
    john: {
      moves: [
        ['melee', 'Sword slash', 'Three sword slashes with long reach.'],
        ['range', 'Crossbow', `Shoots a bolt with medium range. He carries ${P.john.ammo} bolts, ammo bags replenish ${P.john.ammoBag}.`],
        ['smelee', 'Whirlwind slash', 'Spins with his sword three times.' + en('john', 'smelee')],
        ['srange', 'Sword boomerang', 'Throws his sword. It spins through everybody ahead and back to him. Until then he has only his fists and his crossbow.' + en('john', 'srange')],
        ['air', 'Air slash', 'Upwards: throws enemies into the air. Downwards: strikes enemies down.'],
        ['dash', 'Lunge', 'A thrust straight through the line.'],
        ['ult', 'Sword Flurry', `For ${s(P.john.special.duration)} every swing sends out ${P.john.special.flurryCount} flying blades.`]
      ] },
    jane: {
      moves: [
        ['melee', 'Rifle butt', 'Three heavy swings.'],
        ['range', 'Rifle', `Fast, straight shots. She carries ${P.jane.ammo} bullets, ammo bags replenish ${P.jane.ammoBag}.`],
        ['smelee', 'Spinning kick', 'Plants her rifle into the ground, and does a whirlwind kick.' + en('jane', 'smelee')],
        ['srange', 'Grenade', 'Throws an explosive grenade in front of her.' + en('jane', 'srange')],
        ['air', 'Overhead swing', 'Clubs whoever is below her.'],
        ['dash', 'Slide', 'Slides in boot first and trips everybody.'],
        ['ult', 'Golden Gun', `For ${s(P.jane.special.duration)}, her gun shoots 3x as fast, with double damage, unlimited bullets, and can walk while firing.`]
      ] },
    jones: {
      hold: true,
      moves: [
        ['melee', 'Staff combo', 'Three heavy strikes.'],
        ['range', 'Energy bolt', `Fires a medium range energy bolt. ${P.jones.range.energy} energy.`],
        ['smelee', 'Lightning', 'Uses his gauntlet to shock everybody around him.' + en('jones', 'smelee')],
        ['srange', 'Tornado blast', 'Uses his gauntlet to push back everybody ahead.' + en('jones', 'srange')],
        ['air', 'Overhead strike', 'Brings the staff down on whoever is below.'],
        ['dash', 'Gauntlet punch', 'A straight punch that sends them flying.'],
        ['ult', 'Spells', `Hold, press one more. ${P.jones.spells.cost} energy each.`],
        ['', 'Left or right: Fireball', 'Burns its way through everybody in its path.'],
        ['', 'Melee: Spell Sword', `${s(P.jones.spells.spellSword.duration)} of twice the reach and twice the speed.`],
        ['', 'Up: Blizzard', `Slows and freezes every Frighter for ${s(P.jones.spells.blizzard.duration)}.`],
        ['', 'Down: Earthquake', 'Shakes and damages everybody on the screen.'],
        ['', 'Ranged: Arcane laser', 'Cuts through everybody in its line at once.'],
        ['', 'Block: Nature shield', `${pc(P.jones.spells.nature.reduce)} less incoming damage for ${s(P.jones.spells.nature.duration)}. The leaves cut everybody close to him.`]
      ] },
    jaggy: {
      moves: [
        ['melee', 'Claws', 'Two wide rakes and a leap.'],
        ['range', 'Command', `The nearest wolf leaps at the closest Frighter. Has a cooldown of ${s(P.jaggy.command.cooldown)}.`],
        ['smelee', 'Wolf’s Howl', 'Damages and pushes away enemies near him.' + en('jaggy', 'smelee')],
        ['srange', 'Ravage', 'Leaps at the closest Frighter in front of him, however far away, and the whole pack with him.' + en('jaggy', 'srange')],
        ['air', 'Air rake', 'Both claws straight down.'],
        ['dash', 'Pounce', 'Flies at them with both claws for double damage.'],
        ['ult', 'Werewolf', `For ${s(P.jaggy.special.duration)} becomes twice as fast, more than twice as strong, and regenerates health.`]
      ] },
    jerome: {
      moves: [
        ['melee', 'Book slam', 'Three swings.'],
        ['range', 'Holy bolt', `Marks a Frighter. Kill it with the book: heals ${pc(P.jerome.mark.heal)}. ${P.jerome.range.energy} energy.`],
        ['smelee', 'Healing chant', `Hurts everybody around him and heals him by ${pc(P.jerome.smelee.heal)}.` + en('jerome', 'smelee')],
        ['srange', 'Holy Beam', `Marks everybody in its line and dazes them for ${s(P.jerome.srange.stun)}.` + en('jerome', 'srange')],
        ['air', 'Overhead swing', 'Brings the book down on whoever is below.'],
        ['dash', 'Charge', 'Runs them down behind the raised book.'],
        ['ult', 'Holy Army', `${P.jerome.special.angels} angels fight beside him for ${s(P.jerome.special.duration)}.`]
      ] },
    juno: {
      moves: [
        ['melee', 'Kunai combo', 'Six quick cuts, ending in a somersault slash.'],
        ['range', 'Shuriken', `Medium range. She carries ${P.juno.ammo}, ammo bags replenish ${P.juno.ammoBag}.`],
        ['smelee', 'Kunai throw', 'Pierces through any enemies and stays where it lands. Melee attack takes her there with a spinning slash.' + en('juno', 'smelee')],
        ['srange', 'Blow dart', `Poison for ${s(P.juno.srange.poison.time)}: ${P.juno.srange.poison.dps} damage a second, slower, and she hurts them more. Costs ${P.juno.srange.ammo} ammo and` + en('juno', 'srange')],
        ['air', 'Air cut', 'A quick cut downwards. She can jump twice.'],
        ['dash', 'Passing cut', 'One long cut as she runs past them.'],
        ['ult', 'Vanish', `Unseen for ${s(P.juno.special.duration)}, ${pc(P.juno.special.moveMult - 1)} faster and stronger. Bosses still see her.`]
      ] },
    jragon: {
      moves: [
        ['melee', 'Axe combo', 'Three heavy swings. The last one sets them on fire.'],
        ['range', 'Fireball', `Slow, explodes, and sets on fire. Costs ${P.jragon.range.energy} energy.`],
        ['smelee', 'Fire spin', 'One turn with a burning axe throws everybody back and sets them on fire.' + en('jragon', 'smelee')],
        ['srange', 'Flamethrower', `Breathes fire for up to ${s(P.jragon.srange.duration)}. Hold up or down to turn the fire, or left or right for a second to stop.` + en('jragon', 'srange')],
        ['air', 'Axe drop', 'A big swing down on whoever is below.'],
        ['dash', 'Shoulder charge', 'Ploughs through a crowd and sets it on fire.'],
        ['ult', 'Lava Wave', 'A wave of lava rolls in from behind him over the whole stage.'],
        ['', 'Fire stacks', `${F.dps} damage a second for each stack. The more somebody burns, the longer every new stack lasts.`]
      ] },
    jracula: {
      moves: [
        ['melee', 'Claws', 'Three blows that cost some health.'],
        ['range', 'Bat', `Bites the first Frighter it meets. Costs ${P.jracula.range.hp} health.`],
        ['smelee', 'Bat burst', 'Bursts into bats that bite everybody around him. Nothing hits him meanwhile.' + en('jracula', 'smelee')],
        ['srange', 'Drain blood', 'Hold: pulls a Frighter in and drinks.' + en('jracula', 'srange')],
        ['air', 'Air rake', 'Both claws straight down.'],
        ['dash', 'Swoop', 'Low over the ground with both claws.'],
        ['ult', 'Swarm', 'Spawns a bat for every Frighter on the screen, which latches on and leeches health back to him.'],
        ['', 'Bloodthirst', 'The less health he has left, the faster and the stronger he gets.']
      ] },
    jacques: {
      moves: [
        ['melee', 'Rapier', 'Four quick blows: two thrusts, a flat cut and a lunge.'],
        ['range', 'Anchor throw', 'Half the screen out and back in on its rope. Hurts both ways.'],
        ['smelee', 'Anchor swing', 'Once round in front of him: throws everybody back.' + en('jacques', 'smelee')],
        ['srange', 'Anchor hook', 'Hauls in the first Frighter minion it meets and runs it through.' + en('jacques', 'srange')],
        ['air', 'Air thrust', 'Straight down in front of him.'],
        ['dash', 'Lunge', 'A long thrust, point first.'],
        ['ult', 'Cursed Anchor', `For ${s(P.jacques.special.duration)} the anchor floats behind him and flies at whoever comes near in front of him. He cannot use it himself meanwhile.`]
      ] },
    jasper: {
      moves: [
        ['melee', 'Clipboard', 'Three slaps.'],
        ['range', 'Whatever is at hand', `Throws random lab equipment, with varying range and damage. ${P.jasper.range.energy} energy.`],
        ['smelee', 'Explosive beaker', 'Explosive material that goes off in his face and throws everybody back.' + en('jasper', 'smelee')],
        ['srange', 'Elemental flask', 'Throws the flask in his hand. Its colour is its effect: explosion, fire, poison, cold or shock.' + en('jasper', 'srange')],
        ['air', 'Clipboard slap', 'Down on whoever is below.'],
        ['dash', 'Paperwork', 'Clipboard first, straight into them.'],
        ['ult', 'It’s in here somewhere', `For ${s(P.jasper.special.time)}, he throws one flask after the other at everybody on the screen.`]
      ] },
    jackson: {
      moves: [
        ['melee', 'Hoe', 'Four blows. Can combo with the lasso at any point.'],
        ['range', 'Lasso', 'Three lashes: weaker than the hoe, but they reach much further. Can combo with the hoe at any point.'],
        ['smelee', 'Whirling lasso', 'Lashes everybody around him.' + en('jackson', 'smelee')],
        ['srange', 'Catch', 'Throws the loop out and hauls the first Frighter minion right up to him.' + en('jackson', 'srange')],
        ['air', 'Hoe from above', 'Down on whoever is below.'],
        ['dash', 'Charge', 'The hoe straight ahead.'],
        ['ult', 'Horse', `For ${s(P.jackson.special.duration)}: twice the speed, twice the reach with the lasso.`]
      ] },
    jupiter: {
      moves: [
        ['melee', 'Thunder fists', `Three blows. The last one paralyses for ${s(P.jupiter.chain.hits[2].stun)}.`],
        ['range', 'Lightning bolt', `Strikes the first Frighter hard and paralyses everybody next to it. ${P.jupiter.range.energy} energy.`],
        ['smelee', 'Thunderstrike', 'Calls lightning down on himself and throws everybody back.' + en('jupiter', 'smelee')],
        ['srange', 'Lightning beam', `Hits everything in its line at once and paralyses it for ${s(P.jupiter.srange.stun)}, including bosses.` + en('jupiter', 'srange')],
        ['air', 'Air punch', 'A fist straight down.'],
        ['dash', 'Double punch', 'Both fists first.'],
        ['ult', 'Wrath of Heaven', `For ${s(P.jupiter.special.time)} lightning strikes all over the place.`],
        ['', 'Living storm', `Every dash paralyses for ${s(P.jupiter.dash.stun)}.`]
      ] }
  };

  // what only this Fighter can do, in a sentence or two: the Compendium shows it above his skill tree
  const TRAITS = {
    john: 'Hitting on the way up in a jump throws Frighters into the air, where he can keep striking them. Hitting on the way down ends it.',
    jane: 'Her bullets do not drop like a bolt does: they cross the whole screen.',
    jones: `His Ultimate is six spells in one. Hold the button and press a direction or another button: Fireball, Blizzard, Earthquake, Spell Sword, Arcane Laser or Nature Shield.`,
    jaggy: 'Starts every campaign with a wolf at his side. His ranged button sends the wolf at the closest Frighter.',
    jerome: `His holy bolts mark a Frighter. Killing a marked one with the book heals him by ${pc(P.jerome.mark.heal)}.`,
    juno: 'Has an innate double jump, and a combo of six blows instead of three.',
    jragon: `Fire stacks: his flames burn for ${F.dps} damage a second each, and the more a Frighter burns, the longer every new flame lasts.`,
    jracula: 'Bloodthirst: the less health he has left, the faster and the stronger he gets. Claws and bats cost him health.',
    jacques: 'Fights with a rapier and an anchor on a rope. The anchor hurts on the way out and back, and he cannot throw it again before it has returned.',
    jasper: 'Never knows what he throws next: random lab equipment, and a flask whose colour decides between explosion, fire, poison, cold and shock.',
    jackson: 'Blows of his hoe and lashes of his lasso follow each other in any order, in one combo.',
    jupiter: `Paralyses with everything: the last blow of his combo, his lightning bolt, his beam, and every dash for ${s(P.jupiter.dash.stun)}.`
  };
  for (const id in TRAITS) window.GUIDE[id].trait = TRAITS[id];

  /* THE TUTORIAL (startLesson in js/game.js): what the instructor says, one step after the other. do = what has to be done, n = how often, dummy: the straw dummy stands there, any = there is nothing to do but to read.
     {move} {jump} {dash} {melee} {range} {block} {ult} {smelee} {srange} {grab} become the player's own buttons, [melee] [smelee] ... the name of that move of his Fighter, {name} his name, {drop} what he picks up besides hearts. */
  window.LESSON = {
    who: 'Instructor',
    offer: ['Is this your first time here?', 'An old swordsman offers to teach you how to fight. It takes a few minutes.'],
    good: ['Good!', 'Well done!', 'That is it!', 'Not bad at all!', 'Just like that!'],
    steps: [
      { any: true, say: 'So you are {name}. I have fought Frighters for thirty years, and these scars are what I paid for it. Let me teach you, so that you pay less.' },
      { id: 'move', n: 3, say: 'First, your feet. You can walk up and down the road as well, not only along it.', task: 'Walk to the marks with {move}' },
      { id: 'jump', n: 1, say: 'Off the ground, many things pass below you.', task: 'Jump with {jump}' },
      { id: 'dash', n: 2, say: 'Nothing can hit you during a dash. It works in every direction.', task: 'Dash with {dash}' },
      { id: 'melee', n: 3, dummy: true, say: 'Meet my friend here. He never complains. Keep pressing, and your blows become a combo.', task: 'Land 3 hits in a row with {melee}' },
      { id: 'air', n: 1, dummy: true, say: 'You can strike from above as well.', task: 'Jump with {jump} next to the dummy, and hit him with {melee} on the way down' },
      { id: 'dashatk', n: 1, dummy: true, say: 'Put the speed of a dash into a blow.', task: 'Dash at the dummy with {dash} and press {melee} on the way' },
      { id: 'range', n: 1, dummy: true, say: 'Not everything has to be done up close. This is your [range].', task: 'Step back and hit the dummy with {range}' },
      { id: 'grab', n: 1, dummy: true, say: 'When they come too close, take hold of them. {melee} while you hold one is a knee, a direction throws him into his friends.', task: 'Stand close, grab the dummy with {grab}, then throw him with left or right' },
      { id: 'block', n: 2, say: 'Now I throw things at you. A guard only helps against what is in front of you.', task: 'Look at me and hold {block}' },
      { id: 'getup', n: 1, say: 'Sooner or later something knocks you down. Do not just lie there.', task: 'On the ground, press {melee} to get up fighting' },
      { id: 'pick', n: 2, say: 'Fallen Frighters leave things behind. Hearts heal you, {drop}.', task: 'Walk over both of them' },
      { id: 'smelee', n: 1, dummy: true, say: 'Now the Special attacks. They cost energy, the bar below your health, and your blows fill it again. The first one is your [smelee].', task: 'Hit the dummy with {smelee}' },
      { id: 'srange', n: 1, dummy: true, say: 'The other one is your [srange].', task: 'Hit the dummy with {srange}' },
      { id: 'ult', n: 1, dummy: true, say: 'And when the bar is full, your Ultimate: [ult].', task: 'Use it with {ult}', hold: 'Hold {ult} and press a direction or another button for a spell' },
      { any: true, say: 'Every stage has three waves and a boss. After a wave you choose a stat upgrade, after a boss a perk. All your moves stand in the pause menu.' },
      { any: true, end: true, say: 'I have nothing left to teach you, {name}. The night is coming. Go, and come back in one piece.' }
    ]
  };
})();
