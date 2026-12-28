/* FIGHTERS VS FRIGHTERS - what is written in the Compendium (the book in the main menu). Only text: the book itself is drawn in js/game.js.
   fighters: desc = one or two sentences about him, notes = what is special about playing him. His attacks come from js/guide.js, the numbers from the save file.
   frighters: name, desc = one sentence, attacks = [name, what it does], with 'rage' behind it if it only comes below half health. Four of them share one double page, so keep every text short. */
window.LORE = {
  ui: {
    title: 'Compendium', contents: 'Contents', intro: 'Everything that is known about those who fight the night, and about those who come out of it.',
    fighters: 'Fighters', fightersSub: 'Who they are and how they fight', frighters: 'Frighters', frightersSub: 'What is waiting out there',
    exit: 'Exit to main menu', prev: 'Previous page', next: 'Next page', unknown: '???', lockedFighter: 'This Fighter has not joined you yet.', lockedLast: 'This Fighter only joins those who have won with everybody else.', lockedFrighter: 'Not seen yet.',
    played: 'Campaigns played', won: 'Campaigns completed', favourites: 'Favourite perks', noFavourites: 'No perks chosen yet', times: 'x', attacks: 'Attacks and abilities', notes: 'Good to know', killed: 'Killed', rage: 'Below half health', road: 'The Road', roadSub: 'Minibosses', first: 'First stage', middle: 'Middle stage', last: 'Last stage',
    kinds: { melee: 'Melee', range: 'Ranged', smelee: 'Special melee', srange: 'Special ranged', air: 'In the air', dash: 'Dash attack', ult: 'Ultimate' }
  },
  fighters: {
    john: { desc: 'A wanderer who has buried more friends than he can count. He carries a long sword, an old crossbow and no fear at all.',
      notes: ['Carries bolts. Ammo bags give him 5 more.', 'The only one who can strike Frighters up into the air.'] },
    jane: { desc: 'The best shot in three counties, and she will tell you so herself. Whatever comes out of the dark, she would rather meet it from far away.',
      notes: ['Carries bullets. Ammo bags give her 10 more.', 'Her Machine Gun needs no bullets.'] },
    jones: { desc: 'A scholar of forbidden books who has read one too many of them. His staff does the talking, and it is usually very loud.',
      notes: ['Never needs ammo, only energy. Energy crystals fill it up.', 'His Ultimate is not one spell but six. Choose with a direction or a button.'] },
    jaggy: { desc: 'He grew up with the wolves and never quite left the pack. When the moon is right, neither does the beast in him.',
      notes: ['Fast, but with very little health. He finds hearts instead of ammo.', 'Starts every campaign with a wolf at his side.'] },
    jracula: { desc: 'A tired old count who gave up his castle but not his thirst. The closer he is to the end, the more dangerous he becomes.',
      notes: ['Pays for many of his attacks with his own health.', 'Slow on his feet until he starts to bleed.'] },
    jasper: { desc: 'A scientist whose theories were laughed at until they exploded. He does not always know what is in the flask either.',
      notes: ['Never needs ammo, only energy.', 'What he throws is chosen at random.'] },
    jackson: { desc: 'A farmer who has had quite enough of things that walk through his fields at night. He brought a hoe, a rope and his horse.',
      notes: ['Hoe and lasso belong to one combo: change from one to the other at any time.', 'His Special attacks are free while he rides.'] },
    juno: { desc: 'Nobody has ever seen her arrive. By the time anybody notices her, she is already behind them.',
      notes: ['Can jump twice from the start.', 'The quickest hands of all, but she cannot take many hits.', 'Carries 5 shuriken. Ammo bags give her 5 more.'] },
    jacques: { desc: 'An old captain who lost his ship, but kept the anchor. He says that it follows him, and he is not joking.',
      notes: ['Quick with the rapier, slow on his feet.', 'He has to wait for his anchor to come back before he can throw it again.'] },
    jragon: { desc: 'A demon who grew bored of the Inferno and climbed out of it with his axe. He still brings the heat with him.',
      notes: ['The most health of all, but the slowest to turn a fight around on foot.', 'Hard to push back.', 'Fire stacks: the more a Frighter burns, the longer every new flame lasts.'] },
    jerome: { desc: 'An exorcist with a very heavy book and a very short temper. Heaven answers when he calls, most of the time.',
      notes: ['Never needs ammo, only energy.', 'One of the few who can heal himself in the middle of a fight.'] },
    jupiter: { desc: 'The God Emperor, before he fell. He remembers none of it, but the thunder still does what he says.',
      notes: ['Stronger than all the others, and he has to be earned.', 'Everything that his lightning touches is paralysed for a moment.'] }
  },
  frighters: {
    // ---- Gloomy Grave
    zombie: { name: 'Zombie', desc: 'He was buried on a Tuesday and was back on his feet by Thursday.', attacks: [['Swipe', 'A slow blow with both arms.']] },
    zombieThrower: { name: 'Zombie Gravedigger', desc: 'He used to dig the graves, and now he throws what he finds in them.', attacks: [['Rock throw', 'Throws rocks in a high arc from far away.']] },
    zombieRunner: { name: 'Zombie Runner', desc: 'Nobody ever told him that the dead are supposed to shuffle.', attacks: [['Rush', 'Runs straight at you and claws at once.']] },
    zombieBoss: { name: 'The Grave Hulk', desc: 'It took twelve men to carry his coffin, and now he carries it himself.', attacks: [['Heavy blow', 'Swings his coffin like a club.'], ['Rising graves', 'Calls more dead out of the ground.', 'rage'], ['Bone throw', 'Hurls a giant bone.', 'rage']] },
    // ---- Dread Desert
    mummy: { name: 'Mummy', desc: 'Three thousand years of sleep, and somebody had to wake him up.', attacks: [['Swipe', 'A stiff, heavy blow.']] },
    mummyGrabber: { name: 'Bandage Mummy', desc: 'He is coming undone, and he wants you to share it.', attacks: [['Swipe', 'A blow at close range.'], ['Bandage', 'Shoots out a bandage and pulls you in.']] },
    pharaoh: { name: 'Undead Pharaoh', desc: 'A forgotten king who still expects everybody to kneel.', attacks: [['Curse', 'Sends out a slow ball of cursed light.']] },
    pharaohBoss: { name: 'The Cursed Pharaoh', desc: 'He took his whole army into the grave with him, and he has brought it back.', attacks: [['Curse fan', 'Five cursed lights at once.'], ['Summon', 'Calls three Mummies.'], ['Sunbeam', 'Burning light falls from the sky.', 'rage'], ['Sun ray', 'A ray along the whole street.', 'rage']] },
    // ---- Fright Forest
    skeleton: { name: 'Skeleton Warrior', desc: 'All he has left are his bones, his helmet and a grudge.', attacks: [['Sword cut', 'One wide cut with a rusty sword.']] },
    skeletonArcher: { name: 'Skeleton Archer', desc: 'He has no eyes, and he still hardly ever misses.', attacks: [['Arrow', 'Shoots an arrow in an arc from far away.']] },
    werewolf: { name: 'Werewolf', desc: 'A friendly neighbour on every other night of the month.', attacks: [['Claws', 'A quick rake at close range.'], ['Pounce', 'Crouches, then leaps at you.']] },
    werewolfBoss: { name: 'The Alpha Wolf', desc: 'The harmless old man at the edge of the forest was never harmless.', attacks: [['Claws', 'Fast and savage.'], ['Pounce', 'A long leap at your throat.'], ['Howl', 'Two Werewolves come from each side.', 'rage'], ['Moon leap', 'Jumps high and crashes down.', 'rage'], ['Claw wave', 'A gust that blows you away.', 'rage']] },
    // ---- Creepy Cavern
    thrall: { name: 'Thrall', desc: 'He opened the door to the wrong guest, and has served him ever since.', attacks: [['Slash', 'Not quick, but it hurts.']] },
    batMinion: { name: 'Bloodsucker Bat', desc: 'Small, hungry and never alone.', attacks: [['Dive', 'Swoops down, bites and flies off again.']] },
    vampire: { name: 'Vampire', desc: 'Perfect manners, until dinner is served.', attacks: [['Claws', 'A quick cut at close range.'], ['Bite', 'Leaps at your neck and drinks. Hit three times to shake him off.']] },
    vampireBoss: { name: 'The Count', desc: 'He has lived for nine hundred years, and he has been thirsty for all of them.', attacks: [['Claws', 'A cut with both hands.'], ['Bite', 'Leaps at your neck and heals himself.'], ['Bats', 'Sends out five bats.'], ['Swarm', 'Bursts into a cloud of bats.', 'rage'], ['Darkness', 'Puts out the light.', 'rage']] },
    // ---- Lurking Laboratory
    mutant: { name: 'Mutant', desc: 'He signed up for a harmless little experiment.', attacks: [['Fist', 'A slow, heavy punch.']] },
    horror: { name: 'Flying Horror', desc: 'Nobody in the laboratory will admit to having made it.', attacks: [['Slap', 'Hangs still in front of you, then strikes.']] },
    slimeL: { name: 'Skull Slime', desc: 'It ate the lab assistant, and it has kept a souvenir.', attacks: [['Splash', 'Jumps and lands on top of you.'], ['Split', 'Falls apart into smaller Slimes, twice.']] },
    frankBoss: { name: 'The Professor\u2019s Monster', desc: 'Made from the best parts of the worst people, and he never asked for it.', attacks: [['Fist', 'One enormous blow.'], ['Charge', 'Head down, right across the screen.'], ['The Hand', 'Tears off his own hand and lets it loose. It drags you to him.', 'rage']] },
    // ---- Harrowing Harvest
    farmer: { name: 'Haunted Farmer', desc: 'The scarecrow wears the farmer\u2019s hat. Nobody has seen the farmer.', attacks: [['Flail', 'Swings both of his straw arms.']] },
    crow: { name: 'Carrion Crow', desc: 'He is not afraid of scarecrows. They work together.', attacks: [['Dive', 'Circles overhead, caws, then swoops.']] },
    stalker: { name: 'Scarecrow Stalker', desc: 'He only moves while nobody is looking, and nobody is looking.', attacks: [['Claw', 'A cut with one huge claw.'], ['Dash', 'Races along the street, claw first.']] },
    jackBoss: { name: 'Jack the Reaper', desc: 'Every autumn he comes to collect what has grown, and he does not mean the corn.', attacks: [['Claws', 'A wide, tearing cut.'], ['Long arm', 'His arm grows, catches you and drags you in.'], ['Pumpkin bomb', 'Explodes where the ring shows.', 'rage'], ['Harvest', 'Runs through the whole screen, there and back.', 'rage']] },
    // ---- Vile Village
    yureiChild: { name: 'Crawling Child', desc: 'She only wants somebody to play with, forever.', attacks: [['Scratch', 'Crawls up very fast and claws.']] },
    onryo: { name: 'Onryo', desc: 'As long as you cannot see her face, you are still safe.', attacks: [['Claws', 'A cut with long nails.'], ['Fury', 'Come too close, and she becomes more than twice as fast.']] },
    jorogumo: { name: 'Jorogumo', desc: 'From the waist up she is quite charming.', attacks: [['Web', 'Throws a web that slows you down.'], ['Legs', 'Stabs at whoever comes close.']] },
    shinigami: { name: 'The Shinigami', desc: 'He keeps a list of names, and yours is the next one on it.', attacks: [['Twin blades', 'A cut with both katanas.'], ['Whirl', 'Spins after you.'], ['Sword rain', 'Swords fall from the sky.', 'rage'], ['Flurry', 'Cuts his way along the street.', 'rage']] },
    // ---- Haunted Harbour
    pirate: { name: 'Drowned Pirate', desc: 'He went down with his ship, and came back up without it.', attacks: [['Sabre', 'A quick cut with a rusty sabre.']] },
    pirateGunner: { name: 'Pirate Gunner', desc: 'His powder is always dry, which is more than he can say for the rest of him.', attacks: [['Shot', 'One fast bullet. Then he has to load again.']] },
    octopus: { name: 'Flying Octopus', desc: 'It learned to fly because the sea had run out of food.', attacks: [['Ink', 'Spits ink from the air that slows you down.']] },
    abyssBoss: { name: 'The Drowned Dreamer', desc: 'He sleeps at the bottom of the sea, and you are what he dreams about.', attacks: [['Claws', 'A heavy, sweeping blow.'], ['Dream orbs', 'Three balls of light that follow you.'], ['Tidal wave', 'Jump over it.', 'rage'], ['Black rain', 'Slows everything you do.', 'rage']] },
    // ---- Demon's Inferno
    hellhound: { name: 'Hellhound', desc: 'He is a very bad boy.', attacks: [['Lunge', 'Crouches, then leaps with open jaws.']] },
    imp: { name: 'Imp', desc: 'The smallest demon of all, and the one with the most to prove.', attacks: [['Dive', 'Circles overhead, then drops on you.']] },
    tridentDemon: { name: 'Trident Demon', desc: 'He guards the gate, and nobody has ever come back to complain.', attacks: [['Fireball', 'Shoots fire from his trident.']] },
    dragonBoss: { name: 'The Infernal Drake', desc: 'The Inferno was a cold place before he moved in.', attacks: [['Claws', 'A huge, burning blow.'], ['Fireballs', 'Three at once.'], ['Slam', 'Flies up and crashes down on you.'], ['Fire pillars', 'Fire shoots out of the ground.', 'rage'], ['Fire beam', 'A beam from above that follows you.', 'rage']] },
    // ---- Fallen Heaven
    fallenAngel: { name: 'Fallen Angel', desc: 'His wings turned grey on the day that heaven fell.', attacks: [['Sword', 'A quick cut.']] },
    fallenAngelSpear: { name: 'Fallen Spearman', desc: 'He still stands guard, but no longer knows for whom.', attacks: [['Spear', 'A thrust that reaches further than any sword.']] },
    fallenAngelArcher: { name: 'Fallen Archer', desc: 'He never comes down again. Only his arrows do.', attacks: [['Arrow', 'Shoots from the air. Jump to reach him.']] },
    corruptedGod: { name: 'The God Emperor', desc: 'He ruled the heavens until there was nothing left up there to rule.', attacks: [['Giant fists', 'Crushes whatever is in front of him.'], ['Smite', 'Lightning strikes where you stand.'], ['Thunderbolt', 'Throws a bolt that hurts more than anything else.'], ['Fury', 'Lightning everywhere.', 'rage'], ['Heavenly host', 'Calls his angels.', 'rage']] },
    // ---- Spooky Swamp
    toad: { name: 'Mutated Toad', desc: 'Do not kiss it. Somebody already tried.', attacks: [['Bite', 'Hops up and snaps.'], ['Tongue', 'Catches you from far away and pulls you in.']] },
    gspider: { name: 'Giant Spider', desc: 'You have seen it. You will not sleep tonight.', attacks: [['Leap', 'Runs in, crouches and jumps.'], ['Web', 'Slows you down.']] },
    moth: { name: 'Giant Moth', desc: 'It is not drawn to the light, it is drawn to you.', attacks: [['Dust', 'One beat of its wings sends out dust that paralyses.']] },
    witch: { name: 'The Swamp Witch', desc: 'Her soup needs only one more ingredient.', attacks: [['Flasks', 'Fire, poison, cold, shock or an explosion.'], ['Broom', 'Flies along the street and through you.'], ['Cauldron', 'Pours out a strip of acid.', 'rage'], ['Hex', 'Turns you into a frog.', 'rage']] },
    // ---- Cursed Castle
    spectre: { name: 'Spectral Soldier', desc: 'The battle ended two hundred years ago, but nobody has told him.', attacks: [['Sword', 'A cut out of thin air. You can walk right through him.']] },
    ghost: { name: 'Ghost', desc: 'She has forgotten who she is, but not that she is angry.', attacks: [['Swoop', 'Drifts overhead, howls, then swoops.']] },
    armour: { name: 'Possessed Armour', desc: 'There is nobody inside, and that makes it worse.', attacks: [['Battle-axe', 'Slow, but it hits like a falling tower.']] },
    baron: { name: 'The Betrayed Baron', desc: 'His own knights sold him for a bag of silver, and he has been counting it ever since.', attacks: [['Sword', 'A long, heavy cut.'], ['Shield bash', 'Runs along the street behind his shield.'], ['Golden wave', 'One stroke that crosses the whole street.', 'rage'], ['Bouncing shield', 'Throws his shield. It bounces ten times.', 'rage']] },
    // ---- Creepy Carnival
    clown: { name: 'Creepy Clown', desc: 'He is only smiling because he has not noticed you yet.', attacks: [['Claws', 'A quick, mean scratch.'], ['Madness', 'Come too close, and he turns nearly three times as fast.']] },
    jester: { name: 'Evil Jester', desc: 'He knows a thousand jokes, and every one of them ends badly.', attacks: [['Knife throw', 'Throws knives from far away.']] },
    jackbox: { name: 'Jack in the Box', desc: 'Whatever you do, do not turn the handle.', attacks: [['Surprise', 'Jumps up to you, opens, and bites with a very long neck.']] },
    doll: { name: 'The Possessed Doll', desc: 'The showman vanished years ago, but the show still goes on.', attacks: [['Wooden fist', 'A stiff, hard blow.'], ['Gas', 'Breathes out poison along the street.'], ['Giant puppet', 'Grows to an enormous size.', 'rage'], ['Flying arms', 'His fists fly across the street.', 'rage']] },
    // ---- the road
    gargoyle: { name: 'The Gargoyle', desc: 'The church fell down long ago, but he never stopped guarding it.', attacks: [['Swoop', 'Dives along the street.'], ['Rock', 'Drops a rock where the ring shows.'], ['Stone shell', 'Turns to stone and heals.', 'rage']] },
    reaperBoss: { name: 'Death', desc: 'He is never late, and he is never in a hurry.', attacks: [['Scythe', 'A wide, slow cut.'], ['Scythe throw', 'It cuts on the way out and on the way back.'], ['Reap', 'The scythe leaves the screen and comes back.', 'rage'], ['Whirl', 'Spins after you.', 'rage']] },
    murderer: { name: 'The Masked Murderer', desc: 'He has a cellar full of trophies and one empty place on the shelf.', attacks: [['Axe and cleaver', 'Three blows in a row.'], ['Cleaver throw', 'Flies out, hangs in the air and comes back.'], ['Blink', 'Vanishes and appears next to you, spinning.', 'rage']] },
    lurker: { name: 'The Swamp Lurker', desc: 'Every puddle on the road is a little deeper than it looks.', attacks: [['Claws', 'A wet, heavy blow.'], ['Lunge', 'Throws himself along the street.'], ['Brood', 'Four small ones climb out of the water.', 'rage']] }
  }
};
