/* FIGHTERS VS FRIGHTERS - the list of each fighter's moves, as the pause and practice menus show it.
   moves: [button, name, text]. Buttons: melee, range, smelee and srange (the Special attacks: melee or ranged while blocking), ult, air (melee in the air), dash (melee during a dash), block, getup, '' = no button of its own.
   What everybody can do in the same way (block, recovery attack) stands once in `all` and is shown under every list.
   Numbers come from js/balance.js, so they stay right when that changes. Keep the texts short: two lines each, or the list no longer fits next to the fighters. */
(function () {
  const P = window.BALANCE.players, U = window.BALANCE.perks.unique, own = id => ['', 'Own perk: ' + U[id].name, U[id].desc + ' Offered after every boss, stacks.'], pc = v => Math.round(v * 100) + '%', F = window.BALANCE.fire, s = v => v + ' s', G = window.BALANCE.global, en = (id, k) => ` ${P[id][k].energy} energy.`;
  window.GUIDE_ALL = [
    ['block', 'Block', `Takes ${pc(G.block.reduce)} less from the front.`],
    ['blockdash', 'Quick dash', 'While blocking: a dash that way.'],
    ['grab', 'Grab', 'Up close, then melee for a knee or a direction to throw.'],
    ['getup', 'Recovery attack', 'On the ground: up with two blows.']
  ];
  window.GUIDE = {
    john: {
      moves: [
        ['melee', 'Sword combo', 'Three long cuts. The last one sweeps wide and throws everybody back.'],
        ['range', 'Crossbow', `A bolt that drops as it flies, but flies far. He carries ${P.john.ammo}.`],
        ['smelee', 'Whirlwind', 'Three fast turns hit everybody around him.' + en('john', 'smelee')],
        ['srange', 'Golden slash', 'One great cut that sends flying blades across the screen.' + en('john', 'srange')],
        ['air', 'Rising and falling cut', 'Upwards on the way up: throws them into the air. Downwards on the way down: strikes them out of it.'],
        ['dash', 'Lunge', 'A thrust straight through the line.'],
        ['ult', 'Sword Flurry', `For ${s(P.john.special.duration)} every swing sends out ${P.john.special.flurryCount} flying blades.`],
        own('john')
      ] },
    jane: {
      moves: [
        ['melee', 'Rifle butt', 'Three heavy swings for whoever gets too close.'],
        ['range', 'Rifle', `Fast, straight shots across the screen. She carries ${P.jane.ammo} bullets.`],
        ['smelee', 'Pole kick', 'Plants the rifle and whirls round it, boots first.' + en('jane', 'smelee')],
        ['srange', 'Grenade', 'Blows up a whole group. No bullets needed.' + en('jane', 'srange')],
        ['air', 'Overhead swing', 'Clubs whoever is below her.'],
        ['dash', 'Slide', 'Slides in boot first and trips everybody.'],
        ['ult', 'Machine Gun', `For ${s(P.jane.special.duration)}: three times as fast, double damage, endless bullets, and she can walk while firing.`],
        own('jane')
      ] },
    jones: {
      hold: true,
      moves: [
        ['melee', 'Staff combo', 'Three strikes. The last one bursts with light.'],
        ['range', 'Energy bolt', `Three at once in the air. ${P.jones.range.energy} energy.`],
        ['smelee', 'Lightning', 'Shocks everybody around him.' + en('jones', 'smelee')],
        ['srange', 'Tornado blast', 'Blows back everybody ahead.' + en('jones', 'srange')],
        ['air', 'Overhead strike', 'Brings the staff down on whoever is below.'],
        ['dash', 'Gauntlet punch', 'A straight punch that sends them flying.'],
        ['ult', 'Spells', `Hold, press one more. ${P.jones.spells.cost} energy each.`],
        ['', 'Left or right: Fireball', 'Burns its way through everybody in its path.'],
        ['', 'Melee: Spell Sword', `${s(P.jones.spells.spellSword.duration)} of twice the reach and twice the speed.`],
        ['', 'Up: Blizzard', `Slows and freezes every Frighter for ${s(P.jones.spells.blizzard.duration)}.`],
        ['', 'Down: Earthquake', 'Shakes everybody on the screen.'],
        ['', 'Ranged: Beam of light', `Weak, but dazes everybody in its line for ${s(P.jones.spells.beam.stun)}.`],
        ['', 'Block: Nature shield', `${pc(P.jones.spells.nature.reduce)} less damage for ${s(P.jones.spells.nature.duration)}.`],
        own('jones')
      ] },
    jaggy: {
      moves: [
        ['melee', 'Claws', 'Two wide rakes and a leap. The werewolf ends with a long, savage lunge.'],
        ['range', 'Command', `The nearest wolf leaps at the closest Frighter. Ready again after ${s(P.jaggy.command.cooldown)}.`],
        ['smelee', 'Howl', 'The closer they are, the harder it hits.' + en('jaggy', 'smelee')],
        ['srange', 'Ravage', 'Leaps at the closest Frighter with both claws, and the whole pack with him.' + en('jaggy', 'srange')],
        ['air', 'Air rake', 'Both claws straight down.'],
        ['dash', 'Pounce', 'Flies at them with both claws for double damage.'],
        ['ult', 'Werewolf', `For ${s(P.jaggy.special.duration)} almost twice as fast, more than twice as strong, and he heals.`],
        own('jaggy')
      ] },
    jerome: {
      moves: [
        ['melee', 'Holy book', 'Three swings with a very heavy book.'],
        ['range', 'Holy bolt', `Flies half the screen. Costs ${P.jerome.range.energy} energy.`],
        ['smelee', 'Chant', `Hurts everybody around him and heals him by ${pc(P.jerome.smelee.heal)}.` + en('jerome', 'smelee')],
        ['srange', 'Holy Spirit', 'Flies through everybody in its way.' + en('jerome', 'srange')],
        ['air', 'Overhead swing', 'Brings the book down on whoever is below.'],
        ['dash', 'Charge', 'Runs them down behind the raised book.'],
        ['ult', 'Holy Army', `${P.jerome.special.angels} angels fight beside him for ${s(P.jerome.special.duration)}.`],
        own('jerome')
      ] },
    juno: {
      moves: [
        ['melee', 'Kunai combo', 'Six quick cuts, ending in a somersault slash.'],
        ['range', 'Shuriken', `Falls in an arc. She carries ${P.juno.ammo}.`],
        ['smelee', 'Kunai throw', 'Goes through everybody and stays where it lands. Melee takes her there with a spinning slash.' + en('juno', 'smelee')],
        ['srange', 'Blow dart', `Poison for ${s(P.juno.srange.poison.time)}: ${P.juno.srange.poison.dps} damage a second, slower, and she hurts them more. 1 shuriken and` + en('juno', 'srange')],
        ['air', 'Air cut', 'A quick cut downwards. She can jump twice.'],
        ['dash', 'Passing cut', 'One long cut as she runs past them.'],
        ['ult', 'Vanish', `Unseen for ${s(P.juno.special.duration)}, ${pc(P.juno.special.moveMult - 1)} faster and stronger. Bosses still see her.`],
        own('juno')
      ] },
    jragon: {
      moves: [
        ['melee', 'Axe combo', 'Three heavy swings. The last one sets them on fire.'],
        ['range', 'Fireball', `Slow, explodes, and sets on fire. Costs ${P.jragon.range.energy} energy.`],
        ['smelee', 'Fire spin', 'One turn with a burning axe throws everybody back and sets them on fire.' + en('jragon', 'smelee')],
        ['srange', 'Flamethrower', `Breathes fire for up to ${s(P.jragon.srange.duration)}. Walk to stop.` + en('jragon', 'srange')],
        ['air', 'Axe drop', 'A big swing down on whoever is below.'],
        ['dash', 'Shoulder charge', 'Ploughs through a crowd and sets it on fire.'],
        ['ult', 'Lava Wave', 'A wave of lava rolls in from behind him over the whole stage.'],
        ['', 'Fire stacks', `${F.dps} damage a second for each stack. The more somebody burns, the longer every new stack lasts.`],
        own('jragon')
      ] },
    jracula: {
      moves: [
        ['melee', 'Claws', 'Three blows that cost a little blood.'],
        ['range', 'Bat', `Bites the first Frighter it meets. Costs ${P.jracula.range.hp} health.`],
        ['smelee', 'Bat burst', 'Bursts into bats that bite everybody around him. Nothing hits him meanwhile.' + en('jracula', 'smelee')],
        ['srange', 'Drain blood', 'Hold: pulls a Frighter in and drinks. Not for bosses.' + en('jracula', 'srange')],
        ['air', 'Air rake', 'Both claws straight down.'],
        ['dash', 'Swoop', 'Low over the ground with both claws.'],
        ['ult', 'Swarm', 'A bat for every Frighter on the screen. Part of the blood comes back to him.'],
        ['', 'Bloodthirst', 'The less health he has left, the faster and the stronger he gets.'],
        own('jracula')
      ] },
    jacques: {
      moves: [
        ['melee', 'Rapier', 'Four quick blows: two thrusts, a flat cut and a lunge.'],
        ['range', 'Anchor throw', 'Half the screen out and back in on its rope. Hurts both ways. If he is hit, it comes straight back.'],
        ['smelee', 'Anchor swing', 'Once round in front of him: throws everybody back.' + en('jacques', 'smelee')],
        ['srange', 'Anchor hook', 'Hauls in the first Frighter minion it meets and runs it through.' + en('jacques', 'srange')],
        ['air', 'Air thrust', 'Straight down in front of him.'],
        ['dash', 'Lunge', 'A long thrust, point first.'],
        ['ult', 'Cursed Anchor', `For ${s(P.jacques.special.duration)} the anchor floats behind him and flies at whoever comes near in front of him. He cannot use it himself meanwhile.`],
        own('jacques')
      ] },
    jasper: {
      moves: [
        ['melee', 'Clipboard', 'Three slaps. Not his strong suit.'],
        ['range', 'Whatever is at hand', `Six things at random. Tube and lens fly fast and far, microscope and magnet hit hard. ${P.jasper.range.energy} energy.`],
        ['smelee', 'Explosive beaker', 'Goes off in his face and throws everybody back. He gets over it.' + en('jasper', 'smelee')],
        ['srange', 'Flask', 'Breaks with one of five effects: explosion, fire, poison, cold or shock.' + en('jasper', 'srange')],
        ['air', 'Clipboard slap', 'Down on whoever is below.'],
        ['dash', 'Paperwork', 'Clipboard first, straight into them.'],
        ['ult', 'The old box', `For ${s(P.jasper.special.time)} he throws one flask after the other at everybody on the screen.`],
        own('jasper')
      ] },
    jackson: {
      moves: [
        ['melee', 'Hoe', 'Four blows. Goes on with the lasso at any point.'],
        ['range', 'Lasso', 'Three lashes: weaker than the hoe, but they reach much further. Goes on with the hoe at any point.'],
        ['smelee', 'Whirling lasso', 'Lashes everybody around him.' + en('jackson', 'smelee')],
        ['srange', 'Catch', 'Throws the loop out and hauls the first Frighter minion right up to him.' + en('jackson', 'srange')],
        ['air', 'Hoe from above', 'Down on whoever is below.'],
        ['dash', 'Charge', 'The hoe straight ahead.'],
        ['ult', 'Horse', `For ${s(P.jackson.special.duration)}: twice the speed, twice the reach with the lasso, free Special attacks.`],
        own('jackson')
      ] },
    jupiter: {
      moves: [
        ['melee', 'Thunder fists', `Three blows. The last one paralyses for ${s(P.jupiter.chain.hits[2].stun)}.`],
        ['range', 'Lightning bolt', `Strikes the first Frighter hard and paralyses everybody next to it. ${P.jupiter.range.energy} energy.`],
        ['smelee', 'Thunderstroke', 'Calls lightning down on himself and throws everybody back.' + en('jupiter', 'smelee')],
        ['srange', 'Lightning beam', `Hits everything in its line at once and paralyses it for ${s(P.jupiter.srange.stun)}, bosses too.` + en('jupiter', 'srange')],
        ['air', 'Air punch', 'A fist straight down.'],
        ['dash', 'Double punch', 'Both fists first.'],
        ['ult', 'Wrath of Heaven', `For ${s(P.jupiter.special.time)} lightning strikes all over the place.`],
        ['', 'Living storm', `Every dash paralyses for ${s(P.jupiter.dash.stun)}.`],
        own('jupiter')
      ] }
  };
})();
