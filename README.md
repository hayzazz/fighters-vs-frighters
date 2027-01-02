# Fighters vs Frighters

A horror side-scrolling beat 'em up for desktop and phone. Twelve fighters and fourteen stages. A campaign is five of them, and the way there is yours to choose: three waves and a boss in every stage.
Plain HTML5 canvas and JavaScript: no framework, no build step, no server needed. Open `index.html` and play.

**Main menu:** Singleplayer, Multiplayer (Local or Online; each asks: Campaign mode or Versus mode), Practice mode, Compendium, Options and Quit Game. **Campaign mode** is the game with its waves and stages, **Versus mode** is one fighter against another. The list of a fighter's moves is in the pause menu (Moves) and in Practice mode, not where he is chosen: players are meant to find out for themselves.

**To work on it with GitHub and Claude Code:** `extras/SETUP.md`, step by step. **To put a version on GitHub Pages by hand:** unzip `fighters-vs-frighters.zip`, upload what is in it to a repository (`index.html` at the top level), then Settings > Pages > Deploy from a branch. The page has to be https, which GitHub Pages always is, or online play is not allowed by the browser.

## Playing on a phone

Put the game on any static host (itch.io, GitHub Pages, Netlify), or run `python3 -m http.server 8000` in this folder and open `http://<your-computer-ip>:8000` on the phone.
Sideways, the controls float over the game. Upright, they sit in a panel underneath. The first tap starts the sound.

## Controls

Everything can be changed under **Options > Controls** (also in the pause menu). The defaults:

| Action | Keyboard | Controller (Xbox / PlayStation) | Phone |
|---|---|---|---|
| Move, and move the highlight in the menus | WASD or arrows | Left stick or D-pad | Drag anywhere on the left |
| Dash, also up and down the street (1 s to recover, nothing can hit you meanwhile) | O, or double tap a direction | B / Circle, or flick the stick twice | Flick the stick twice |
| Jump | Space | Y / Triangle | JUMP |
| Melee (tap 3 times for a combo) | J (or Z) | A / Cross | MELEE |
| Ranged (Jaggy: Command) | K (or X) | X / Square | RANGED |
| Jump attack | Melee or Ranged in the air | same | same |
| Block (hold) | I (or E) | RB / R1 | BLOCK, on the left |
| Special melee attack | Block + Melee | same | same |
| Special ranged attack | Block + Ranged | same | same |
| Recovery attack | Melee while lying on the ground | same | same |
| Grab, right in front of him; then Melee = knee, a direction = throw | Block + Left or Right, or Melee + Ranged together | same | same, or the gap between the two buttons |
| Dash attack | Dash, then J | Dash, then A / Cross | Flick twice, then MELEE |
| Dash jump, a long and low leap; Melee on the way = dash jump attack | Dash, then Space (then J) | Dash, then Y / Triangle (then A / Cross) | Flick twice, then JUMP (then MELEE) |
| Ultimate ability (Jones: hold, then a direction, melee, ranged or block) | L (or C) | LB / L1 | ULTIMATE |
| Pause | Esc or P | Menu / Options | Button at the top |
| Mute | M | View / Share | Button at the top |

## Local multiplayer

Two players on one computer (hidden on phones). Choose keyboard + controller, two controllers, or one keyboard. A controller joins when any button on it is pressed. Sharing a keyboard (no dash key unless you pick one under Controls; a direction twice always works):

| | Move | Melee | Ranged | Jump | Ultimate | Block |
|---|---|---|---|---|---|---|
| **Player 1** | WASD | F | G | Space | T | E |
| **Player 2** | Arrows | K or Num 1 | L or Num 2 | J or Num 0 | ; or Num 3 | U or Num . |

- Player 1 picks a fighter, then player 2 picks a different one. Perks go in the same order; each player gets his own random perks, and both may have the same one.
- When one falls, the other fights on. After the wave he may revive him at half health **instead of** taking a perk. Beating the boss brings everybody back: both choose twice and start the next stage at full health. When both are down the run is over.
- Players cannot hurt each other. Whoever touches a pickup gets it. An enemy goes for the nearer player and a crowd shares itself out; a blow or a hazard hits everybody it reaches.
- Balance: `global.coop` in `js/balance.js`. Enemies have 1.5x health and normal damage, waves are 1.5x as big and arrive faster, bosses have 2.2x health. `node extras/tools/balance_bot.js john+jane` plays a whole run with two.
- In the code (`js/game.js`): `P` is the fighter being worked on. Everything that belongs to one fighter is swapped in and out with him by `as(q, fn)`; `each(fn)` runs something for both, `seek` picks whom an enemy goes for, `strike` lets a blow hit both.

## Online multiplayer

Two players on two devices; computers and phones can play together. One hosts and gets a code of six letters, the other one enters it. The host then chooses Campaign or Versus mode, difficulty and rounds, everybody picks his fighter on his own screen, with his own controls, and in Versus the host chooses the arena last. The code is good for as long as the host stays on that screen.

- Only fighters that are unlocked on your own device can be picked. In the campaign the two take different ones, in Versus both may take the same.
- Either player can pause. If the other one leaves or his connection breaks, a Versus match ends, and in a campaign you fight on alone.
- What is beaten together counts for the unlocks of both, as in Local multiplayer.

**How it works** (`js/net.js`, and the ONLINE part of `js/game.js`): both devices run the whole game in the same steps of 1/60 second and only send each other their buttons, 5 bytes a step, directly from one to the other (WebRTC). The buttons take effect 2 to 14 steps late, as little as the connection allows, so that both have them in time. For this both must calculate exactly the same: the dice are shared (`NET.seed`), sounds and pictures use dice of their own, and `EXACT` replaces the sine, power and logarithm functions, which are not the same in every browser. Every half second both compare a checksum. If it ever differs, the host sends his state, both build everything anew from it (`netRestore`) and the wave or round starts again.

- **When you change the game, keep this rule:** nothing that decides the fight may depend on the screen, the clock, the frame rate or the settings of one device. Raise `VERSION` in `js/net.js` with every version you publish: two different versions refuse to play together instead of drifting apart.
- **What it depends on:** the two find each other through the free public server of PeerJS (0.peerjs.com). It only passes the addresses on; the game itself does not run through it. It comes without any guarantee, and in some company, school or mobile networks a direct connection is not possible. For your own server run `npx peerjs --port 9000` and set `window.FOF_PEER = { host: 'your.server', port: 443, secure: true }` before the game loads.
- **For Steam:** only `js/net.js` has to be replaced, by the lobbies and the relay network of Steam. It has five functions (`open`, `send`, `fast`, `close`, `up`); the rest of the game does not know what carries the buttons.

## Versus mode

One fighter against another, against the computer (Singleplayer), against a second player on the same computer (Local multiplayer) or online.

- Player 1 picks a fighter, then the opponent is picked, then the arena. Easy / Normal / Hard (against the computer) and one to three rounds to win are set at the top of the page with the fighters (`#vsBox`). Back takes the last choice back, and on the page with the arenas each of the two can be changed while the other one stays (`vsChange`). The same fighter may be taken twice: the second one wears the other look, or a blue tint while that is still locked.
- A round lasts 90 seconds. When time runs out, whoever has the larger share of his health left wins it.
- The controls are the campaign's. A blow of the combo holds the other one just long enough for the next. Whoever is held like that sways in a stagger of his own (`hurt` in the sheets). A blow that meets a guard does a fifth of its damage, stuns nobody and pushes the other one back a little; Jracula's grip goes through it. Every heavy hit knocks him down; a dash attack only pushes and staggers him. Nothing can hit him until he is up again and for a moment after that, but this protection ends as soon as he attacks (`vsStep`). Every further hit in a row does less damage. Every ordinary blow stops the action for an instant (`pause`).
- **In the air** (`juggle` in `js/versus.js`; `vsJuggle`, `vsFly`, `vsAfter`, `vsReach` in `js/game.js`): the last blow of the combo lifts the other one off his feet, and until he lands he can be hit again. So can whoever is struck out of a jump. Every hit throws him up again, a little less each time, and away; the third one or a heavy hit sends him off, and then nothing can touch him until he is up. A jump cuts the last swing short to go after him, and a dash towards him ends just in front of him.
- A button pressed shortly before a fighter is free again (after a swing, a stagger or a fall) still counts (`buffer`). A blow of the combo moves him a few steps up or down the street by himself, to be level with the other one (`align`, `vsLine`).
- Dash attacks are weaker and slower than in the campaign and can be hit back. Bolts, bullets and shuriken come back by themselves. The energy bar fills by itself (2 a second), by hitting and by being hit, and carries over to the next round. Jones' earthquake and Jragon's lava wave can be jumped.
- **Grabs** go through a guard: Melee + Ranged together, right in front of the other one. The hold lasts 1 second at most; a knee hurts and shortens it, a direction throws him. Whoever is grabbed cannot get loose by himself: he is thrown, or the hold runs out. Both at once cancel each other out. Numbers: `grab` in `js/versus.js`.
- No perks and no pickups. Matches unlock nothing, fighters who are still locked in the campaign are locked here too (in Practice mode as well) (the cheat code ALL opens them; `allOpen` in `js/versus.js` does it for everybody), and developer mode is off during a match.

The winner of a round has a pose of his own (row `win` in the sheets; `WINS`, `vsPose`, `winPic` in `js/game.js`, poses in `extras/tools/r3d/guard.py`).

**The balance is separate.** Versus has its own numbers in `js/versus.js`; the campaign never reads that file. They were set by letting the computer play against itself, last for version 0.1.106 (`power` of every fighter). In the last test every pair met 120 times (7,920 rounds in all, spread over the three difficulties):

| | John | Jane | Jones | Jaggy | Jerome | Juno | Jragon | Jracula | Jacques | Jasper | Jackson | Jupiter |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rounds won | 49% | 51% | 51% | 50% | 52% | 48% | 47% | 50% | 49% | 48% | 50% | 54% |

A round takes about 34 seconds. Some fighters are easier to play than others: on Easy and on Hard the numbers are further apart than here.

## Fighters

| | Health | Melee | Ranged | Special melee | Special ranged | Ultimate ability | Dash attack | In the air |
|---|---|---|---|---|---|---|---|---|
| **John** | 174 | Sword 20, long reach | Crossbow 10, 10 bolts, about 635 px | Whirlwind slash: three full turns, 20 energy | Sword boomerang: the sword flies as far as a bolt (635 px) and back to him, hits everybody on both ways, 30 energy. Until it is back he has his fists (35% of his sword) and his crossbow | Sword flurry, 10 s; his sword is gold | Sword thrust | Rising slash going up: throws them into the air. A long cut down coming down: strikes them out of it |
| **Jane** | 156 | Rifle 20 | Rifle 19, 50 bullets | Spinning kick: whirls twice round the planted rifle, 20 energy | Grenade, no bullets, 30 energy | Golden Gun, 10 s; her rifle is gold | Sliding kick, trips | Rifle swing, one flat shot |
| **Jones** | 170 | Staff 20 | Energy bolt 8, 5 energy | The gauntlet goes into the ground, then lightning, 25 energy | Tornado: a straight punch and a blast of wind over a third of the screen, 38 damage and a long way back for whoever stands close, 15 at the far end, 20 energy | Six spells, see below | Gauntlet punch | Staff arc, three bolts |
| **Jaggy** | 89 | Claws 12, very fast; the last blow is a leap (as a wolf: a long lunge with both claws) | Command: the nearest wolf leaps at the closest enemy in front of him (behind him if there is none) and bites once, ready again after 0.5 s | Howl on all fours: the closer, the harder, 25 energy | Ravage: leaps at the closest enemy in front of him with both claws, however far away (behind him up to `range`), and every wolf with him, 20 energy | Werewolf, 10 s, 1.95x speed, claws x2.3 | Flying pounce | Claw arc |
| **Jracula** | 135 | Claws 17 at full health, 28 near death; costs health | A bat, 31, costs 3 health | Bat burst: bursts into bats and comes together in the same place, two bites of 18 for everybody around, whatever his thirst, 25 energy | Hold: drags the nearest minion over and drinks from it, 25 energy | A bat for every enemy on the screen: latches on for 10 s, 8 damage a second, sends 12% back as health | Swoop with both claws | Claw arc, bat |
| **Jasper** | 130 | Clipboard 12, three slaps | One of six things at random, 5 energy: test tube and magnifying glass 16 (fast, 2/3 of a screen), round flask and beaker 25 (half a screen), magnet 38 (half a screen), microscope 38 (a quarter) | Explosive beaker: goes off in his face, 62 all round; nothing can hurt him until he has shaken it off, 20 energy | A flask, a third of a screen, 10 energy. One of five: explosion 44, fire 26 and 3 s of burning, poison 10 for 10 s, cold 10 and half speed for 10 s, shock 26 and 1 s of paralysis | It’s in here somewhere: for 3 s a flask every 0.2 s, each at another enemy | Clipboard first | Clipboard, one more thing thrown |
| **Jackson** | 150 | Hoe 17.5, four blows | Lasso 12, three lashes that reach 160 px and go through everybody, no energy | Whirling lasso: five lashes of 16 to everybody around him, 20 energy | Catch: the loop flies a third of a screen and hauls the first minion right up to him. Bosses are only hit. 20 energy | His horse, 10 s: twice the speed, twice the reach with the lasso | The hoe straight ahead | Hoe from above, one lash |
| **Juno** | 109 | Kunai 14, six quick hits | Shuriken 20, 5 of them, 3/4 of a screen | Throws the kunai; melee then teleports her to it with a spinning slash, 10 energy | Blow dart: a poisoned needle, 1 shuriken and 20 energy | Vanish: ordinary enemies lose sight of her for 10 s, all her damage x1.5, 1.5x as fast | Running cut | Double jump with a somersault (three jumps with Feather Boots), kunai cut, shuriken |
| **Jacques** | 148 | Rapier 15, four quick blows: two thrusts, a flat cut, a lunge | Throws the anchor off his back half a screen far and hauls it in again: 15 on the way out and on the way back. If he is hit meanwhile it comes straight home | Anchor swing: once round in front of him on its rope, 34, throws back, 15 energy | Anchor hook: 3/4 of a screen, hauls the first minion in and runs it through for 74. Bosses are only hit. 20 energy | Cursed Anchor, 10 s: the anchor comes loose, floats behind him and flies at whoever comes near in front of him, 28 to everybody around the one it hits, about 1.5 times a second. No throw, swing or hook meanwhile | A long lunge | A thrust, the anchor |
| **Jragon** | 196 | Axe 22 | Fireball 16.8, 10 energy | Fire spin: one turn with the burning axe, throws everybody back, one stack of fire, 20 energy | Flamethrower, a stack of fire every half second, 50 energy. Up and down turn the fire by up to 10 degrees (`angle`, rows `combo_u` and `combo_d`), left or right, held for a second (`leaveHold`), ends it | Lava wave from behind him over the whole stage, 90 | Burning shoulder charge | Axe arc, fireball |
| **Jerome** | 136 | Holy book 17 | Holy bolt 9, 5 energy, half a screen, marks whoever it hits | Healing chant: heals 6%, burns everyone nearby, 30 energy | Holy Beam: 10 damage to everybody in its line, stuns for 2 s, bosses too, and marks them, 50 energy | Holy army: five angels fight for 10 s | Charge behind the raised book, stuns | Book arc, holy bolt |
| **Jupiter** | 140 | Fists 22.5, the third blow paralyses for 0.5 s | Lightning bolt 37, 10 energy; paralyses the one it hits and everybody next to him for 0.5 s | Thunderstrike: lightning on himself, 110 all round, 50 energy | Lightning beam: everything in its line at once, 60 and paralysed for 1 s, bosses too, 50 energy | Wrath of Heaven, 5 s: a bolt every 0.17 s, always on an enemy, 31 each | Both fists first | A punch, the bolt |

**Jacques' anchors** are shots of type `anchor` (`throwAnchor`, `updAnchor`, `updHook`, `updSwing` in `js/game.js`). While one is out he can do nothing else; when his act ends for any reason, it flies home. The rope and the tentacles are drawn dot by dot (`ropeDraw`, `armDraw`). During his Ultimate the anchors are `P.anc` (`unmoor`, `updAnc`, `ancItems`): each looks for the nearest enemy in front of him, three times the reach of the rapier away at most. Several of them share the enemies out, best in different lines; a single enemy gets them all. He is drawn from the sheet `jacques_free` then, which has no anchor on his back.

**Jasper's throws** (`throwItem`, `flaskBurst`, `updFlask`, `updBox` in `js/game.js`; `range.items` and `flasks` of `players.jasper`): what he throws is decided as his arm goes back, so it can be seen in his hand. Which flask comes next (`P.flNext`) is decided when the last one is thrown: the one he carries has its colour (red explosion, orange fire, green poison, blue cold, yellow shock), and its name stands behind his Special ranged attack at the bottom left of the screen. The colours are pictures laid over him, made by `extras/tools/flaskhand.py`: run it after every change to his sheets, before `extras/tools/pack.py`. The poison is the same as Juno's, and like hers it only adds to the damage of the one who threw it. Fire, poison, cold and shock do not reach somebody behind his guard.

**Jackson's combos** (`range.hits`, `chain`, `crack`, `updLasso`): the hoe and the lasso count on from each other. Hoe, lasso is the first blow of the hoe and the second of the lasso. A tap during a blow is remembered. The lasso counts as a melee attack for every perk. The rope is worked out in every frame (`whipLine`): each piece of it does what the hand did a moment earlier. While he rides he is drawn from the sheet `jackson_ride`; `riding()` says when.

**Jupiter** is meant to be about one and a half times as strong as the others in the campaign: whoever unlocks him has already won with everybody else. In Versus he is as strong as they are. `shock` is what paralyses; every dash of his does it too (`players.jupiter.dash`). Only the beam works on bosses.

**Blocking** (`global.block`; `startBlock`, `guarding`, `guardHit` in `js/game.js`; row `block` in the sheets): he stands still for as long as the button is held and takes 80% less from everything that comes from the front. It takes 3 times as much to knock him off his feet. A crow at his throat, a bandage round his body and the blows that floor everybody are stopped by it too. From behind he is as open as ever. The Ultimate can be started out of the guard. Left or right pressed **after** the guard went up is a grab that way (`blockGrab`); a direction that was already held does not count. The dash button works out of the guard too.

**Turning:** an enemy or boss keeps the side he faces as soon as his melee swing begins, wind-up included. Whoever gets behind him is safe.

**Bodies** (`global.body`; `walk`, `slips`, `solid`, `updBodies`): nobody walks straight through anybody. Whoever keeps pushing for a third of a second slips past. A dash, a jump, the Specials, Juno's Ultimate and the Phantom Shroud ignore everybody. Enemies that stand inside each other drift apart; they never push a fighter.

**The Special attacks** (`smelee` and `srange` of each fighter; `trySpecial`, `startCombo`, `updCombo`): Block + Melee and Block + Ranged. Both cost energy and nothing else (Juno's dart also a shuriken); there are no waiting times, except for John and Jane: half a second after either of them is over (`specialWait`). Pressed during a blow they cut the end of it short, and it does not matter which of the two buttons goes down first. `move` says which one it is. While an Ultimate that lasts is running (John, Jane, Jaggy, Juno) they are free (`spCost`).

**Grabs** (`global.grab`; `wantGrab`, `updGrab`, `hurl`, `thrownAt`; rows `grab`, `ghit`, `throw`, `held` in the sheets, poses in `extras/tools/r3d/grabs.py`): left or right behind the guard, or melee and ranged within 0.075 s of each other, right in front of a minion. It costs nothing, and what the first of the two buttons had already begun is taken back. While he holds somebody: melee = a knee (three at most), a direction = the throw, also up or down the street; the thrown one knocks over everybody in his way. Nothing can hurt the fighter during the throw. Bosses, everything that flies, the possessed armour, the spider woman and the biggest slime are too heavy (`noGrab`). Jracula's grip, Jacques' chain and Jackson's lasso are still there as their Special ranged attacks.

**Recovery attack** (`global.recover`; `riseUp`, `updGetup`): 0.3 s after he has fallen, melee gets him up into a crouch with one blow to the front and one behind him. Nothing can hit him for most of it.

**John's juggle** (`jumpMelee.rise.launch`, `global.juggle`; `launch`, `spike`): the rising slash throws ordinary enemies into the air, the falling one strikes them down again. Not bosses and nothing that flies.

**Dash jump** (`global.dashJump`, `leapAttack` of each Fighter; `startLeap`, `leapStep`, `startLeapAttack`, `leapMelee`, `leapLand` in `js/game.js`): a jump during a dash, or just after it, is a long, low leap. `P.leap` is there for as long as he flies; the stick only slows him. Melee on the way is the dash jump attack: one blow straight ahead that lifts whoever it hits (minions like John's rising slash, not bosses and nothing that flies), and a blow that landed is over as soon as he touches the ground, so that the next one can follow. In Versus (`dashJump`, `leapAttack` in `js/versus.js`) it opens a combo or goes on with one in the air; a guard stops it, and a miss leaves him standing there. Rows `djump` and `djatk` in the sheets, poses in `extras/tools/r3d/leaps.py`, test: `extras/tests/dashjump.py`.

**Poison** (`srange.poison` of Juno; `poison`, `updPoison`): 5 damage a second for 10 s, 25% slower, and 25% more damage from everything Juno does herself. A second needle starts the time anew.

**Jerome's mark** (`mark` of `players.jerome`; `anoint`, `bookHit` in `js/game.js`): holy bolts and the Holy Beam mark Frighters for 8 s, a golden cross over the head. A marked one that he kills with the book heals him by 4% of his health. With Mark of Judgement the first blow with the book also sets off an explosion, and whoever that kills heals him too if he was marked. In Versus there is no mark without the perk.

**Jones' spells:** hold the Ultimate button and his staff glows; the next press casts, letting go does nothing. Left or right: Fireball that way (50, sets on fire). Melee: Spell sword (10 s, 2x reach and speed). Up: Blizzard (8 s, half speed, 2.5% a second). Down: Earthquake (37.5%, bosses 10%). Ranged: Arcane laser (75 damage at once to everybody in its line, no stun). Block: Nature shield (10 s, 25% less damage, and the leaves do 8 damage every half second to whoever is close, `leafCut`). Each costs 50 energy (`spells.cost`); his bar has a marker at every 50. A direction he is already walking in does not count until it is pressed again. Code: `aimSpell`, `castSpell`, `aimGuide`.

**Fire** (`fire` in `js/balance.js`; `ignite`, `updFire`, `burnDraw` in `js/game.js`, sprite `burning`): Jragon's third axe blow, his shoulder charge, his fireballs, flamethrower and lava wave, and Jones' fireball, set enemies alight. Every hit is a stack of 5 damage a second that burns for its own 3 seconds, and 1 second longer for every stack that is already alight (3, 4, 5 ... seconds); stacks add up and never stun. Flamewalker and Demon's Fury set enemies alight too, but the two share one stack: touching them again only starts its 3 seconds anew. The Baby Drake has one stack of its own in the same way. Both add to every other fire (`src` in `ignite`).

**The look of the sprites** (`FLAT` in `extras/tools/r3d/hd.py`): three flat shades of every colour, polygon edges smoothed away (`smooth_normals`), no grain. `CLEAN` in the same file (v0.1.95) draws eyes without soft edges, gives patches of a few pixels to their surroundings (`islands`), lifts nearly black colours (`lift`) and darkens the far limbs; `LOOK=0` in the environment draws as before.

**John's sword boomerang** is a shot of type `sword` (`updSword`, `swordDraw`). While it is out `swordOut()` is true and he is drawn with the sheets `john_free`; `bare()` is also true until a punch that has begun is over.

**The Compendium** (a Fighter's right-hand page: his Special attacks, his Ultimate and `trait` from `js/guide.js`, his skill tree from `js/skills.js`; `bookTree`, `bookTip`) (texts: `js/compendium.js`, cover and paper: `extras/tools/bookart.py`) (`BOOKP`, `openBook` in `js/game.js`; `met`, `kill`, `book` in `js/save.js`): every stage has two pages, its four minions on the left and its boss on the right, and the monsters of The Road come last. An enemy is shown as soon as it has been on the screen in a campaign. Practice, Versus and developer mode do not count.

**Chance encounters** (`campaign.meets` in `js/balance.js`, `MEETS` in `js/game.js`): one between every two stages, on The Road (`road: true`, no stage of its own). `rollMeet` picks it when a boss is dead, the map shows the fighter walking (`onMapRoad`), `startMeet` runs it. Each is a list of steps: a box of text, a fade, a scene, a fight. The horde is a normal wave. The challenger is Versus with `G.vs.meet`: `startDuel` puts Versus fighters with the campaign's perks in the place of the real ones, `duelOff` brings those back. Online the host answers, and a repair begins the encounter again. `monster` is a boss fight on The Road (`startMonster`): `G.route.mon` says which one, `meets.monster.who` which perk it gives. The Mysterious Challenger comes exactly once in every campaign, before a stage that is drawn at its start (`route.duel`). The Angel's Gift (`meetAngel`) can come once at most, after stage 3 or 4. In developer mode N chooses which comes next. `MEET=challenger node extras/tools/balance_bot.js john` tests one of them.

**Dogs and wolves** (`dogs` in `js/balance.js`, `updDogs`): Jaggy starts with a grey wolf and gets more from his skills; everybody else can get one dog (Animal Companion). They behave the same. Each has its own place near its master (`HEEL`) and keeps his speed there (`pv`). An enemy within 250 px of him is chased and bitten every 0.7 s until it is dead; more than 370 px away from him it lets go and runs back. Several share the enemies out and attack from different sides.

**Juno's kunai** cuts everyone it passes, lands after half a screen and stays there (never outside the picture). Until she has it back she cannot cut, only throw shuriken. Press melee, on the ground or in the air, to appear beside it and slash everyone around her, or walk over it. While she has vanished only bosses can still see and hurt her.

**Jracula's thirst** goes from 0% at full health to 100% at 1 health. He has three sets of sprites: calm up to 33%, `jracula_mad` up to 66%, `jracula_wild` above (`lookOf`; poses in `extras/tools/r3d/jracula.py`, `mood` in `styles.py`). The more of it, the harder and faster he strikes and the faster he runs. At 99% he does exactly as much damage per blow, strikes as often and moves as fast as Jaggy the werewolf: `js/balance.js` works his upper limits out from the werewolf's numbers at the end of the file. A claw attack costs 1.6% of the health he has left above 1 point, so it gets cheaper as he weakens and is free at 1 health. A bat always costs 3 health and always does 31 damage; it needs more than 3 health. His own attacks never kill him.
Block + Ranged, held, pulls the nearest minion in front of him over (460 px, never a boss) and drinks from it: 40 damage a second, 70% of it back as health. Catching somebody costs 25 energy and 3% of the health he has left. It ends when Ranged is let go, when the victim dies or when he is knocked down. Numbers: `thirst`, `melee.hpCost`, `range.hp`, `special`, `smelee` and `srange` in his block in `js/balance.js`; code: the Jracula section of `js/game.js`. Every minion has a `drained` animation for it, and one for being hit or stunned (`hurt`; `reels` and `reelFrame` in `js/game.js`, `REEL` in `extras/tools/r3d/moves.py`).

**Necronomicon:** every 7th enemy killed rises for 8 s and runs its own enemy behaviour against its old friends (`raiseGhost` in `js/game.js`).

**Energy** is counted in points, on the Energy bar. Everybody starts with room for 100, Energy Boost adds 10. Melee and ranged hits give 4 (Juno 2), an energy crystal 10, and everybody gets 2 every second (`global.energyRegen`). An Ultimate takes 100, a spell of Jones' 50, a bolt of his or of Jerome's 5, Jragon's fireball 10, a Special attack what the table says. What has been paid for with energy earns none, and neither does Jerome's holy bolt. Code: `canPay`, `pay`, `gain`.

**Drops** suit whoever made the kill: ammo for John, Jane and Juno, energy crystals for Jones, Jerome, Jragon, Jracula, Jacques, Jasper, Jackson and Jupiter, extra hearts for Jaggy (`ammoDrop`). **Ammo bags** give John 5 bolts and Jane 10 bullets (`ammoBag`). Both start every stage full.

**The campaign** (`campaign` in `js/balance.js`; `openMap`, `choosePlace`, `updMap`, `drawMap` in `js/game.js`) is five stages: the graveyard or the forest, three of the ten middle stages, and Hell or the fallen heaven. Between two stages the map opens. It shows only what has been beaten and the two roads that can be taken now; a middle stage that has been offered does not come back in the same campaign, and the road not taken goes back into the fog. How hard a stage is depends on when it is played (`levels`); `tune` in each stage evens the places out. With two players, player 1 (online: the host) chooses the way. The pictures come from `extras/tools/r3d/mapart.py`.

**A stage** is three waves, then the boss alone. After the third wave's perk the fighter walks to his mark and the boss makes his entrance (`ENTER` and the `enter...` functions in `js/game.js`). Health and ammo carry over from the waves. During the fight an ammo drop or a heart appears every 16 s (`bossSupplies`). The last stage has its own numbers for that (`supplies`), and no perk after its boss.

**The stages:** graveyard (Grave Giant), desert (Cursed Pharaoh), forest (Alpha Wolf), cave (Count), mad scientist's laboratory (the Professor's Monster), haunted farming town (Jack the Reaper), abandoned Japanese village (the Shinigami), haunted harbour (Drowned Dreamer), witch's swamp (the Swamp Witch), cursed castle (the Betrayed Baron), creepy carnival (the Possessed Doll), sinister sector (the Cosmic Commander), Hell (Infernal Drake), the fallen heaven (the Fallen Deity).

**The harbour** has undead pirates with cutlasses, gunners who fire once and then have to load for two seconds (`reload` on the ability), and flying octopuses that spit ink (`arrow.ink`): slower for two seconds. The flying horrors, which come close and slap instead of diving (`slap`, `updSlap`), live in the laboratory now.

**The swamp** (all in `js/game.js` under SPOOKY SWAMP and CURSED CASTLE, sprites in `extras/tools/r3d/swamp.py`): toads that hop, bite and pull people over with their tongues (`grab` with `tongue`), giant spiders that leap and spin (`webball`), and giant moths whose dust paralyses for a second and does no damage. **The Swamp Witch** stays at jump height (`witchMove`), throws one of Jasper's five potions, and sweeps along the ground on her broom. Below half health a strip of acid covers a third of the street for 20 s (never two at once; `updAcid`, jumping over it is safe), and her hex makes a frog of everybody for 2 s (`toFrog`), who can still be hurt.

**The castle** (`extras/tools/r3d/castle.py`, no parallax): ghosts and spectral soldiers one can walk through (`noBody`), and possessed armour, slow, tough and heavy. **The Betrayed Baron** strikes, and charges behind his shield. Below half health he sends golden blades along the street and throws his shield, which bounces five times, always in line with the fighter, and then flies home (`bshield`). Meanwhile he fights without it (`bare`, the rows ending in `_n`).

**The carnival** (`js/game.js` under THE CREEPY CARNIVAL, sprites in `extras/tools/r3d/carnival.py`): clowns that turn once somebody is near (`mad`), jesters that throw knives, and the jack in the box (`box`, `updJack`). **The Possessed Doll** punches and breathes gas. Below half health he becomes `big`: other pictures (`doll2`) and two arms that are creatures of their own (`dollArm`, `limb`). They strike with him and fly across the street (`armfly`). Arms and legs count for half (`limbHit`, `lowHit`).

**The sector** (`js/game.js`: `MINDS.skitter`, `MINDS.infested`, `MINDS.sandworm`, `MONS.rifle`, `breakout`, `claws`, `tendrils`, `stretch`, `updCube`, `commanderDraw`, `enterCommander`; tested by `extras/tests/fourth.py`): Grey Aliens that walk up and strike; Crawlers in groups (`group`) that climb up the edge of the screen and along the top (`climb`), let go above somebody and can be hit off it; Infested Soldiers whose arm shoots out along a lane (`limb`); and the Alien Worm (`burrow`), which nobody can hurt under the ground. **The Cosmic Commander** is teleported in and speaks made-up lines in an alphabet of his own (`GLYPHS`, new every time: `gibber`). He shoots and strikes with his rifle. Below half health he drops it, tendrils grow out of his back, and the EMP cube over his head goes off every 5 s (`emp`): only a dash at that moment avoids it. Models in Blender: `aliens3d.py` with `alienkit.py` and `alienrows.py` (who, which poses), turned into sprites by `alienpix.py NAME` (raw pictures in `~/fvf-aliens`); the scenery is `sector3d.py` and `sector.py` (scenery 16), all in `extras/tools/r3d/`. What its sounds should be like: `extras/SOUND_SPEC_SINISTER_SECTOR.md`; until they are recorded the recipes in `js/audio.js` play.

**The waves** (`waves` of every stage in `js/balance.js`; `dealWave`, `nextUp` in `js/game.js`): how many of every hundred are of which kind, for each of the three waves. The numbers are exact, only the order is drawn, and the first few are always the simplest kind. How many come is `campaign.levels[].crowd`. The Road has no `waves` and draws by chance.

**The fourth Frighter minion of every stage** (`mind` in `js/balance.js`; `MINDS`, `mindGuard`, `mindTakes`, `mindBlow`, `mindDead`, `mindFrame` in `js/game.js`; pictures in `extras/tools/r3d/fourth.py`; tested by `extras/tests/fourth.py`). Those who help the others (`solo`) come one at a time:

| | |
|---|---|
| Bloated Corpse | swells when he is killed and bursts (ring on the floor); hurts Frighters as well (`burst`) |
| Scarab Swarm | nibbles at whoever stands in it; heavy blows and shots count more (`nibble`) |
| Living Stump | sleeps until somebody passes; his roots hold a Fighter until he has struck twice (`grasp`, `P.root`) |
| Blood Priestess | heals another Frighter from afar until she is hit (`mend`) |
| Tesla Zombie | electrifies the floor around him; striking him by hand while he glows costs health (`zap`) |
| Sewn Beast | charges along a lane, and kicks whoever stands behind it (`ram`, `kick`) |
| Lantern Ghost | Frighters in her light are 40% faster, until the lantern breaks (`light`) |
| Barnacle Brute | blocks everything from the front, except while he strikes and gets his breath back (`claw`) |
| Magma Crawler | leaves a trail of fire (`trail`) |
| Fallen Choirboy | his song puts shields on up to three Frighters (`song`, `ward`) |
| Bog Leech | cannot be hit under the mud; holds on and drinks energy until she has been hit three times (`drink`) |
| Hunchbacked Butler | throws cutlery straight, crockery in an arc, and goblets whose puddle slows (`serve`) |
| Pickpocket Monkey | takes half of the ammo or energy and runs; whoever kills him gets it back, with a heart (`steal`) |

**Hit stun:** an ordinary enemy that is struck loses the attack it was making (`flinch`). Bosses, minibosses, and damage over time do not work that way.

**Jack the Reaper** (`updReach`, `updBomb`, `updHarvest`): his arm grows out along a lane that shows on the floor (`length` in balance.js); block, jump or step aside, or it drags you to him.

**The slimes** only move by jumping (`hop` in `js/balance.js`, `updHop`) and fall apart into two smaller ones when they die (`split`, `splitSlime`); the smallest just die.

**The Professor's Monster** (`updCharge`, `updHand`): slams the ground close up and charges along a lane that shows. At half health he pulls one hand off and throws it. The hand is an enemy of its own (`frankHand`, `minor`: a boss with its own, smaller bar): it scurries, jumps, and now and then (red ring) grabs somebody and drags him to its owner for two seconds. It dies with him; he does not need it to live.

**The village** has crawling children, a woman who is slow until somebody comes near (`veil`), and the spider woman, whose web balls halve the walking speed for a second (`webT`).

**Death** (`reaperBoss`) is the Shinigami of old without his mask; the masked pictures are still made by `portcast.reaper(mask=1)`. What the Shinigami, the Gargoyle and the Masked Murderer do is `MONS` in `js/game.js` (state `mon`).

**Death's scythe** is a shot of its own (`updScythe`). He throws it a short way along a lane that shows on the floor and calls it back; it cuts both ways.

**What a boss says on his way in** is `SAY` in `js/game.js`: the lines (all in capitals), where his mouth is, the shape of the bubble (`say`, `yell`, `alien`), how long it stays and how fast the letters come. `say()` draws the bubble once in dots of 3 pixels and starts the voice. Boss voices are packed wordless vocal effects. Their fallback is made in `js/audio.js` (`voice()`: a rough tone through three moving resonances, syllable by syllable; no recordings). While he talks he plays his `talk` row. The Dreamer's letters are the dot pictures in `RUNES`.

**Bosses below half health** (`phase2` in `js/balance.js`) have two special moves each and take turns with them: one, a pause, the other, a pause, and so on, never two at once (`runs2`). The Alpha Wolf has only his first, the leap. The second ones (`alt`; `ALT` and `updLaser` in `js/game.js`, poses in `extras/tools/r3d/enrage.py`):

| | |
|---|---|
| Grave Giant | takes a bone out of his coffin and throws it in an arc at where you stand |
| Cursed Pharaoh | levels his ankh; a lane on the floor shows where the beam will cross the screen |
| Count | laughs, and for 2 seconds only he can be seen |
| Jack the Reaper | shows all his claws and sweeps along his line, off the screen, and a second later back along the line you are standing on. (His first one: a pumpkin bomb out from behind his back; the ring shows where it lands) |
| Professor's Monster | throws his hand, once, and charges more often from then on |
| Shinigami | charges down the lane that shows with both katanas. (His first one: for 5 seconds swords fall wherever somebody stands) |
| Death | lifts his scythe level and spins after you for 3 seconds. (His first one: the scythe flies off the screen and comes back on your line) |
| Gargoyle | lands and turns to stone: nothing hurts him for 2 seconds and he gets a little health back, never above half |
| Swamp Lurker | calls; four of his small ones climb out of puddles round him |
| Masked Murderer | vanishes and appears, spinning, where the red ring was |
| Drowned Dreamer | makes it rain for 5 seconds: everybody walks at half speed (dashes and jumps are as fast as ever) |
| Infernal Drake | hovers at the right edge and breathes a stream of fire at the ground for 5 seconds. It goes for where you were half a second ago and has a top speed, so a dash or Juno's kunai shakes it off |
| Fallen Deity | calls five grey angels down from the sky, who fight as ordinary enemies |

**Damage** has one bonus: whatever raises it raises every attack (melee, ranged, Special, Ultimate, fire, dogs and the perks that hurt). Each attack keeps its own base strength.

**Stat upgrades** (`perks.minor`), one after every wave, and they stack:

| | |
|---|---|
| Vitality | Max health +5%, 5% less damage taken (each one multiplies with the rest), and 1 more health back every 5 seconds |
| Weapons Training | All damage +10%, all attacks 5% faster |
| Lasting Power (John, Jane, Jaggy, Juno, Jacques, Jackson) | Ultimate ability 2 s longer, energy comes in 10% faster |
| Energy Boost (Jones, Jerome, Jragon, Jracula, Jasper, Jupiter) | Room for 10 more energy, and it comes in 15% faster |

**Perks** (`perks.major`) come from bosses: a choice of three, two random neutral ones and the one that only this boss gives (`boss` in `perks.major`; whoever has it already gets a third neutral one). What one boss has offered no later boss offers again (`P.seen`). The three pairs of wings are neutral perks (`wing`): they are meant to be far stronger than everything else, for whoever is lucky enough to meet the dying angel. Nobody can have two pairs.

**Skills** (`js/skills.js`: texts, numbers, and the tree in `skillTree`): every Fighter has ten of his own in four rows. After each of the first four bosses, once the perk is chosen, everybody learns one skill of the next row (`openReward`, `G.turns`, `skillOffers`); the fifth boss gives none. In the first row both are open, after that only those that the last one leads to: 1A to 2A or 2B, 1B to 2B or 2C, 2A to 3A, 2B to both, 2C to 3B, 3A to 4A or 4B, 3B to 4B or 4C. Nothing stacks and nothing has to be unlocked. `treeHtml` draws the screen. `P.sk` holds what a Fighter has learned; `sk(id)` gives the numbers of a skill he has, `skN(id, k)` one of them or 0. What a skill keeps in mind during a fight stands in `skFresh`. Icons of skills, perks and stat upgrades: 3D models in `extras/tools/r3d/icons3d.py`, rendered by Blender 4.5 (`~/blender/blender`, or the path in `BLENDER`) and made into pixels by `iconpix.py`; run `python3 extras/tools/r3d/iconpix.py`, then `pack.py`. (`iconset.py` and `skillicons.py` are the older flat ones; `fx3d.py` still makes the ghost wolf from them.) In Practice mode every skill can be switched on by itself.

Tested by `extras/tests/skills.py`. `SKILLS=1A,2B,3A,4B node extras/tools/balance_bot.js john` plays a campaign along one way through the tree.

**John**

| | |
|---|---|
| 1A Art of the Blade (`blade`) | Melee attacks do 20% more damage and are 15% faster. |
| 1B Crossbow Mastery (`mastery`) | Bolts do 100% more damage and pierce 1 more Frighter. Every melee kill gives 2 bolts back. |
| 2A Riposte (`riposte`) | After a successful block the next sword attack does triple damage. Ready again 2 seconds after that attack. |
| 2B Skyward (`skyward`) | Jump attacks do 50% more damage. Hitting with one lets John jump once more in mid-air. |
| 2C Quick Reload (`quickload`) | Shoots 40% faster and carries 5 more bolts. |
| 3A Shockwave (`shockwave`) | The third sword slash and the downward slash in the air send a wave along the ground. |
| 3B Triple Shot (`tripleshot`) | Every third shot fires three bolts for the price of one. In the air every shot does. |
| 4A Golden Sword (`goldensword`) | Every sword slash sends out a flying blade, all the time. The Ultimate sends out more of them. |
| 4B Falling Star (`fallingstar`) | The downward slash in the air crashes into the ground, hurting and stunning everyone around. Frighters in the air take 50% more damage. |
| 4C Explosive Bolts (`explobolts`) | Every bolt explodes when it hits. John gets 1 bolt back every 2 seconds. |

**Jane**

| | |
|---|---|
| 1A Point Blank (`pointblank`) | Bullets do up to 50% more damage the closer the target is. Every melee attack that hits gives 1 bullet back. |
| 1B Ricochet Bullet (`ricochet`) | Every 4th bullet bounces and hits a second Frighter nearby. |
| 2A Steel Boots (`steelboots`) | Melee attacks do 25% more damage. Slide and Spinning Kick stun 1 second longer. |
| 2B Heavy Grenades (`heavynades`) | Grenade blasts are 30% bigger and grenades cost 10 less energy. |
| 2C Extended Magazine (`extmag`) | Carries 25 more bullets and shoots 20% faster. |
| 3A Boomstick (`boomstick`) | The third swing of the rifle sets off an explosion in front of Jane. |
| 3B Demolition Expert (`demolition`) | Every 10th bullet that hits explodes and hurts everyone close by. |
| 4A Shock Trooper (`shocktrooper`) | Every melee hit also fires a free bullet through the Frighter. |
| 4B Carpet Bombing (`carpetbomb`) | Throws three grenades at once, and they leave fire behind. |
| 4C Bullet Storm (`bulletstorm`) | The longer Jane keeps firing the faster she shoots, up to twice as fast. Golden Gun lasts 4 seconds longer. |

**Jones**

| | |
|---|---|
| 1A Battle Mage (`battlemage`) | For 8 seconds after a spell or Special attack the staff hits 30% harder and every hit gives 1 more energy. |
| 1B Clear Mind (`clear`) | Regains 3 more energy every second. |
| 2A Runed Staff (`runedstaff`) | The third strike of the staff fires three free energy bolts. |
| 2B Storm Gauntlet (`stormgaunt`) | Lightning and Tornado do 40% more damage and cost 5 less energy. |
| 2C Weaver of Elements (`weaver`) | A spell is 40% stronger if it is not the same as the one before. |
| 3A Charged Staff (`chargedstaff`) | After a Special attack the next 5 hits with the staff also shock everyone nearby. |
| 3B Overflow (`overflow`) | A spell makes the next Special attack free. A Special attack makes the next spell 20 energy cheaper. |
| 4A Runeblade (`runeblade`) | Spell Sword lasts twice as long and reaches 3 times as far instead of twice. |
| 4B Eye of the Storm (`stormeye`) | The Tornado stays for 3 seconds, pulls Frighter minions in and strikes them with lightning. |
| 4C Archmage (`archmage`) | Every spell is cast a second time at half strength. |

**Jaggy**

| | |
|---|---|
| 1A Sharp Claws (`sharpclaws`) | Claws do 15% more damage, and max health is 10% higher. |
| 1B Wolf Pack (`wolf`) | One more wolf joins the pack, and all of them bite 20% harder. |
| 2A Lone Wolf (`lonewolf`) | The wolf leaves for good. 30% more damage, 15% more health, and Command becomes Jaggy’s own leap. |
| 2B Full Moon (`fullmoon`) | Every kill as a Werewolf makes the transformation last 1 second longer, up to 12 seconds in all. |
| 2C Pack Leader (`packleader`) | Command sends every wolf at once. |
| 3A Savage Leap (`savageleap`) | Pounce, Ravage and the leap of the Lone Wolf do 50% more damage. Every kill with them gives 10 energy. |
| 3B Call of the Wild (`callwild`) | Howl makes Jaggy and the wolves 30% stronger for 8 seconds. |
| 4A Rip and Tear (`ripntear`) | Claws leave bleeding wounds that add up. The last attack of the combo tears them all open at once, on bosses too. |
| 4B Alpha (`alpha`) | While Jaggy is a Werewolf the wolves grow huge and bite twice as hard. A Lone Wolf has 40% stronger claws as a Werewolf instead. |
| 4C Endless Pack (`endlesspack`) | Two more wolves. Frighter minions they kill have a 50% chance to come back as ghost wolves for 10 seconds. |

**Jerome**

| | |
|---|---|
| 1A Mark of Judgement (`judgement`) | The first hit with the book on a marked Frighter also causes a holy explosion. |
| 1B Guiding Light (`guidinglight`) | Holy bolts do 60% more damage and pierce 1 more Frighter. |
| 2A Heavy Scripture (`heavyscript`) | The book does 40% more damage to marked Frighters. |
| 2B Restorative Mastery (`restore`) | Everything that heals Jerome heals 50% more. |
| 2C Radiance (`radiance`) | Holy Beam does triple damage and costs 15 less energy. |
| 3A Absolution (`absolution`) | Killing a marked Frighter with the book marks the two nearest ones. |
| 3B Guardian Angel (`guardangel`) | One angel always fights beside Jerome. Each of its hits heals 2 health. |
| 4A Last Judgement (`lastjudge`) | The third swing of the book strikes every marked Frighter on the screen. |
| 4B Overflowing Grace (`grace`) | Healing above full health becomes a shield of up to 40. Whenever Jerome heals, Frighters nearby are hurt. |
| 4C Heavenly Host (`heavenhost`) | Three more angels come with the Ultimate, it lasts 5 seconds longer, and their hits mark. |

**Juno**

| | |
|---|---|
| 1A Deadly Precision (`crit`) | All attacks have a 15% chance to land a critical hit for double damage. |
| 1B Bouncing Blades (`bounceknife`) | Shuriken and Blow darts bounce on to 1 more Frighter. |
| 2A Quick Hands (`quickhands`) | The melee combo is 20% faster, and its last attack always does double damage. |
| 2B Shadow Dance (`shadowdance`) | Jumping to the kunai hides Juno for 1.5 seconds, and the next attack does 150% more damage. |
| 2C Hidden Pockets (`pockets`) | Carries 5 more shuriken, and Blow dart uses none. |
| 3A Backstab (`backstab`) | Attacks from behind or while unseen do 60% more damage. |
| 3B Ring of Steel (`steelring`) | Jumping to the kunai throws shuriken in all directions for free. |
| 4A Thousand Cuts (`thousandcuts`) | The last attack of the combo hits everyone around Juno three times. |
| 4B One with the Night (`onenight`) | Kunai throws are free. Jumping to the kunai hides Juno for 3 seconds, every kill while hidden adds 1, up to 6 in all. Then 4 seconds until it works again. |
| 4C Rain of Blades (`bladerain`) | Throws three shuriken for the price of one, and they poison. |

**Jragon**

| | |
|---|---|
| 1A Molten Edge (`moltenedge`) | Every hit with the axe sets Frighters on fire. |
| 1B Greater Fireball (`greatfire`) | Fireballs explode 40% wider and cost 3 less energy. |
| 2A Dragon Scales (`scales`) | Takes 10% less damage, and Frighters that land a melee attack catch fire for 2 seconds. |
| 2B Hellfire (`hellfire`) | Burning Frighters burn 1 second longer and take 3 more damage per second. |
| 2C Molten Core (`moltencore`) | Fireballs leave a burning pool on the ground for 3 seconds. |
| 3A Stoke the Flames (`stoke`) | The axe does 10% more damage for every stack of fire on the target, up to 50%. |
| 3B Wildfire (`wildfire`) | Burning Frighter minions explode when they die and set others on fire. |
| 4A Earthsplitter (`earthsplit`) | The third swing of the axe tears open a line of lava ahead. |
| 4B Eternal Flame (`eternal`) | Frighter minions burn until they die. Bosses burn twice as long. |
| 4C Dragon’s Breath (`dragonbreath`) | Throws three fireballs at once, and Flamethrower costs half. |

**Jracula**

| | |
|---|---|
| 1A Taste for Blood (`taste`) | Bloodthirst also grows with every Frighter on the screen, as if 5 more health were lost for each. |
| 1B Hungry Bats (`hungrybats`) | The bat of the ranged attack does 30% more damage and heals 2 health when it bites. |
| 2A Nothing to Lose (`nothinglose`) | Below half health, claws cost no health and Jracula takes 20% less damage. |
| 2B Blood Pact (`bloodpact`) | Draining a Frighter to death gives 50% more damage for 10 seconds. |
| 2C Twin Bats (`twinbats`) | The ranged attack sends two bats. |
| 3A Blood Feast (`bloodfeast`) | A kill with the claws makes the next Drain free. A Drain makes the claws 20% faster for 8 seconds. |
| 3B Vampire Thrall (`vthrall`) | Frighter minions Jracula kills have a 20% chance to rise and fight for 5 seconds. Drained ones always do. |
| 4A Undying Thirst (`undying`) | Once per stage Jracula survives a deadly blow and is untouchable for 4 seconds, at full Bloodthirst. |
| 4B Blood Lord (`bloodlord`) | Drain pulls in three Frighter minions at once and drinks from all of them. |
| 4C Lord of Bats (`lordbats`) | Three bats always circle Jracula and attack by themselves. |

**Jacques**

| | |
|---|---|
| 1A Duellist (`duellist`) | Every rapier hit in a row on the same Frighter does 5% more damage than the one before, up to 50%. |
| 1B Another Anchor (`anchor2`) | One more anchor flies with every anchor attack, for 40% of the damage. |
| 2A Footwork (`footwork`) | The rapier is 20% faster, and the lunge out of a dash does double damage. |
| 2B Reel Them In (`reelin`) | The hook catches 2 more Frighter minions and costs 10 less energy. |
| 2C Dead Weight (`deadweight`) | The anchor slows whoever it hits by 75% for 1 second, bosses by 40%. |
| 3A Opening (`opening`) | The rapier does 40% more damage to anyone hit by a lunge or the anchor in the last 3 seconds. |
| 3B Undertow (`undertow`) | The returning anchor drags Frighter minions along. |
| 4A Master’s Thrust (`masterthrust`) | The fourth blow of the rapier pierces everyone in a long line for triple damage. |
| 4B Keelhaul (`keelhaul`) | The hook catches every Frighter minion in its line and runs them all through. |
| 4C Unmoored (`unmoored`) | A cursed anchor always floats beside Jacques and strikes by itself, and he can still throw his own. |

**Jasper**

| | |
|---|---|
| 1A Volatile Mixture (`volatile`) | All explosions are 30% bigger and do 30% more damage. |
| 1B Lab Stocktake (`stocktake`) | Every throw is followed by another random one for 40% of the damage. |
| 2A Safety Goggles (`goggles`) | The beaker costs 5 less energy, and Jasper takes 30% less damage for 6 seconds after it. |
| 2B Lasting Reactions (`lasting`) | Fire, poison, cold and paralysis from flasks last 50% longer. |
| 2C Rushed Experiment (`rushed`) | Throws lab equipment and flasks 30% faster. |
| 3A Chain Reaction (`chainreact`) | Explosions and flasks do 40% more damage to Frighters that are burning, poisoned, frozen or paralysed. |
| 3B Contaminated (`contaminated`) | Lab equipment has a 25% chance to have the effect of a random flask. |
| 4A Critical Mass (`critmass`) | The beaker explodes three times, each time bigger. |
| 4B Perfect Formula (`formula`) | Every flask has two effects at once. |
| 4C Clear the Shelves (`clearshelf`) | Throws three things at once. |

**Jackson**

| | |
|---|---|
| 1A Sharpened Hoe (`sharphoe`) | The hoe does 20% more damage and swings 20% wider. |
| 1B Long Rope (`longrope`) | The lasso does 25% more damage and reaches 25% further. |
| 2A Groundbreaker (`groundbreak`) | The fourth blow of the hoe knocks down all Frighter minions nearby. |
| 2B Harvest Rhythm (`chain`) | From the 4th hit in a row on, every hit does 4% more damage than the one before. |
| 2C Hogtie (`hogtie`) | Every lasso hit has a 10% chance to tie up a Frighter minion for good. |
| 3A Reap (`reap`) | Every 5th hit in a row is a full circle with the hoe for double damage. |
| 3B Crack the Whip (`crackwhip`) | From the 4th hit in a row on, hits with the lasso stun for 1 second. |
| 4A Grim Harvest (`grimharvest`) | The hoe kills Frighter minions below 30% health at once. Bosses below 30% take 50% more damage from it. |
| 4B Endless Harvest (`endlessharv`) | Hits in a row may be twice as far apart, and every 10th sets off a free Whirling lasso. |
| 4C Born to Ride (`borntoride`) | The horse stays 5 seconds longer and tramples whoever it runs into, for 200% of the melee damage. |

**Jupiter**

| | |
|---|---|
| 1A Storm Fists (`stormfists`) | Every hit with the fists sparks over to 1 more Frighter for 30% of the damage. |
| 1B Chain Lightning (`chainbolt`) | Lightning bolts jump on to 1 more Frighter for 75% of the damage. |
| 2A Thunder Step (`thunderstep`) | Dashes do triple damage, and the next punch after one does double damage. |
| 2B Lingering Shock (`shock`) | Frighter minions stay paralysed 1 second longer. |
| 2C Conductor (`conductor`) | Lightning bolts do 20% more damage and cost 4 less energy. |
| 3A Static Discharge (`discharge`) | Every 5 seconds an electrical field hurts everyone nearby and stuns Frighter minions for 1 second. |
| 3B Overload (`overload`) | Paralysed Frighters take 40% more damage. |
| 4A Fists of Heaven (`heavenfists`) | Every punch paralyses for half a second, and the third calls down lightning. |
| 4B Heart of the Storm (`stormheart`) | Paralysis spreads to everyone close by and hurts again when it ends. |
| 4C Wrath Unbound (`wrathless`) | Every third lightning bolt is a free Lightning beam. |

**The other perks** (numbers: `perkNums`):

| | |
|---|---|
| Feather Boots | 100% faster, a second jump whose puff of air shoves minions away |
| Flamewalker | Embers follow his feet for 5 s |
| Thunder Dashers | The dash goes 3x as far, 40 damage, paralyses for 0.5 s |
| Coat of Cure | 0.6% of his health back every second, twice as much once nobody has hit him for 5 s (a blow on his guard does not count) |
| Demon's Fury | A burning ring round him |
| Spirit Guard (from the Betrayed Baron) | Every 6th blow meets a shield: 80% less damage, no knockdown (`spiritBlock`) |
| Animal Companion (not for Jaggy) | A dog |
| Berserker's Blindness | The lower his health, the more damage he does: nothing at full health, +60% at 1% (`rageK`); his eyes glow red (`perkEyes`) |
| Grave Bell | Tolls every 8 s: all minions are stunned for 1 s (`updBell`) |
| Ninja Tactics | 22% chance that an attack misses him (`evades`). Dark grey shadows trail behind everything he does (`shades`) |
| Mechanical Eye (not for Jaggy and Jackson) | Projectiles do up to 90% more damage the further they have flown (`farK`) |
| Poison Touch | Every hit is a dose of poison: 2 damage a second and 10% slower, up to ten doses. Ten stop a minion altogether; a boss never gets slower than half speed (`touch`, `updTox`) |
| The Monster's Hand (from the Professor's Monster) | The hand fetches minions one by one and holds them in front of him, 15 damage a second meanwhile (`updFriendHand`) |
| Witch's Hex (from the Swamp Witch) | Every 6 s a minion on the screen is a harmless frog for 5 s (`updHex`) |
| Demon, Angel, Celestial Wings (from the dying angel on the road, one pair only) | 50% more damage; 75% less damage taken; 5 energy a second. Every pair gives a second jump (`wingOf`, `airJump`) |
| Ventriloquist's Doll (from the Possessed Doll) | Copies every ordinary shot and every Special ranged attack that throws or shoots something, for 30% of the damage (`dollCopies`) |
| Baby Drake | Spits a fireball with every ranged attack, 26 damage and fire |
| Thorns Aura | Three times the damage back |
| Necronomicon (from the Grave Giant) | Every 8th enemy killed fights for him |
| Holy Ankh (from the Cursed Pharaoh) | Every 4th enemy hit bursts, 20 damage |
| Spirit Guardian | A ghost repeats the last blow of the combo at 225%, stuns for 1.5 s |
| The Count's Presence (from the Count) | 4% of melee damage back as health |
| Icy Touch | Melee slows by 50% for 4 s and does 5 damage a second meanwhile, bosses too (`updIce`) |
| Shinigami's Shroud (from the Shinigami) | Walks through everybody: 28 damage, 50% slower for 3 s, no stun |
| Jack's Little Helper (from Jack the Reaper) | A tiny Jack throws a pumpkin bomb for every 6 seconds of full energy, 36 damage (`updHelper`) |
| Lurker's Feet (from the Swamp Lurker) | Jump while Block is held: down into a puddle, up out of another at least half the field away, every 5 s (`lurkDive`) |
| Stone Form (from the Gargoyle) | Tap Block twice: 2 s of stone, 10% health, ready again after 15 s (`stoneForm`) |
| Death's Touch (from Death) | Every 5th hit on a minion kills it (`deathTouch`) |
| Blood Frenzy (from the Masked Murderer) | 3% faster for every minion on the map (`frenzyK`) |
| Hands of the Wolf (from the Alpha Wolf) | Melee 30% faster |
| Energy Efficiency | Everything costs 30% less energy: Ultimates from 70, Jones' spells 35 (`costOf`) |
| Enchanted Hammer | Circles him: 26 damage, stuns minions for 0.75 s (`updHammer`) |
| Philosopher's Stone (only on the road; costs a quarter of his maximum health for the rest of the campaign) | Once, he gets up again at half health instead of dying (`stoneSave`, `stoneRise`) |
| Kraken's Tentacles | Six arms out of his back; now and then each of them strikes somebody close by: 14 damage, knocked back (`updKraken`, `krakenItems`) |
| Eyes of the Dreamer (from the Drowned Dreamer) | A blocked blow stuns the minions a quarter of the screen in front of him for 1.25 s (`dreamStare`, `dreamHead`): his head appears round the two eyes that hang over the fighter; Spirit Guard's shields count too |
| Jupiter's Blessing | Electricity on both hands (`voltHand`). The last blow of the combo does 40% more and paralyses Frighter minions for 0.5 s (`blessHit`) |
| Mirror Charm | Half of the projectiles that hit him from the front fly back at three times their damage (`reflect`, sprite `mirror`) |
| Magic Skin | A blue rim that soaks up 25 damage, back after 8 s without being hit (`skinAura`) |
| Substitution Decoy | A little straw man follows him; a dash makes it grow and Frighters go for it for 2 s, again 6 s later (`dropDecoy`, `lured`, `strawPet`) |
| EMP Cube (from the Cosmic Commander) | A cube over his head; every Special attack and Ultimate stuns all Frighters, 1 s per 100 energy spent (`empWave`, sprite `empcube`) |

Since 0.1.104 the Neutral perks are meant to be a bit stronger than the boss perks, which a Fighter is sure to be offered.

**How they were balanced (v73):** `extras/tools/balance_bot.js` played some 5000 campaigns with one single perk each (`PERK=poison LONE=1`), and the health lost was compared with campaigns without any. They used to lie between nothing and 57% less, now most of them take off 10 to 28%. What the bot cannot judge (it dodges badly, shoots little and never walks through anybody on purpose) was set by hand.

**Feather Boots** and the **Baby Drake** (`updDrake`, `drakeShot`; sprites `babydrake`, `drakefire`) are drawn by `breeze` and `drakeDraw`. Every fighter has a `flip` row for the second jump (`somersault` in `extras/tools/r3d/moves.py`). Three major perks (`necro`, `ankh`, `spirit`) hang an item behind the fighter's head: `relicDraw` in `js/game.js`, sprite `relics`. **The Count's Presence** follows the outline of the sprite (`vampAura`); **Icy Touch** hangs on the fighter's hands: `hands` in `sprites/layouts.js` holds both hand positions for every frame, measured on the 3D models by `extras/tools/r3d/hands.py` (`build3d.py` does it too). Numbers: `perks` and `perkNums` in `js/balance.js`.

**The tutorial** (texts and steps: `LESSON` in `js/guide.js`; `offerLesson`, `startLesson`, `updLesson`, `lessonHit` in `js/game.js`) is offered in the solo campaign as long as nobody has played a campaign on this save and the setting `tutorial` is not `done` (`firstTime`). It is a practice room with a lesson in it (`G.test.les`), so nothing is saved. Its place is the last stage in `js/balance.js` (`lesson`, `road: true`: never offered on the map), its pictures are `stage15` in `extras/tools/r3d/stages.py` and `extras/tools/r3d/lesson.py` (the instructor and the straw dummy). `python3 extras/tests/lesson.py` plays it from beginning to end.

**Practice mode** starts at once with the fighter you practised with last. Its menu (T, or in the pause screen) has every fighter and look you have unlocked, his moves, all perks and the settings of the room. Every Frighter minion can be summoned (`TM.foe`, `pickFoe`). Nothing done there is saved.

**Cheat codes** (Options; `CODES` in `js/game.js`):

| | |
|---|---|
| `ALL` | Unlocks all fighters, and all Variant looks. This is saved |
| `DEV` | Developer mode: no damage taken (he still flinches, is knocked down, grabbed and slowed like anybody else), endless energy, no waiting times. In a run P skips the wave and B brings in the boss at half health (both are also in the pause menu), U switches one-hit kills, H shows the hit boxes. Works in the campaign and in practice, never in Versus or online. It stays on until the code is entered again or the game is closed, and runs played with it unlock nothing (`devRuns` in `js/balance.js`) |

## Files

| | |
|---|---|
| `js/balance.js` | Every damage, health, speed, spawn, drop and timing number. Edit and refresh |
| `js/versus.js` | The same for Versus: its rules, what differs for each fighter, and how good the computer is on each difficulty |
| `js/bot.js` | The computer's fighter in Versus |
| `js/game.js` | The game itself |
| `js/art.js` | Loads the sprite files a stage needs, lets go of the others, draws single frames |
| `js/bgfx.js` | Living backgrounds and weather. A stage with `indoor: true` in `js/balance.js` (the laboratory) stands still: nothing slides behind anything else |
| `js/pixel.js` | Makes every line, circle and glow that the game draws itself come out in square pixels (`NBPixel`) |
| `js/audio.js` | Web Audio mixer, packed sound loader and live synthesis fallback |
| `sounds/` | All 327 effects and 30 music loops in separate scripts for offline play |
| `extras/Sound-Preview.html` | Double-click to compare old and new sounds. Excluded from the release |
| `js/guide.js` | The list of every fighter's moves, and the texts of the tutorial |
| `js/net.js` | Online play: codes, connection, sending |
| Variant effects | Jragon green (`_g`), Jerome red (`_r`), John's Ultimate blue (`_b`), Jane's rifle blue during hers (`jane_gold_v`), Juno purple (`_p`): `palOf`, `hueOf` in `js/game.js`, `hue` in `extras/tools/r3d/skins.py`. Jane: `dynamite`; bullets are grey in both looks (`bullet_grey`), golden during the Ultimate (`bullet`) and blue during the one of her Variant (`bullet_blue`). Jaggy: `wolf_v`. Jracula: `vbat_v`. Jones: spell names in UnifrakturMaguntia (SIL Open Font License), inside `index.html` |
| `js/vendor/` | PeerJS 1.5.5 (MIT licence), only loaded when somebody opens Online multiplayer |
| `js/skills.js` | The skill tree of every Fighter: texts and numbers |
| `js/save.js` | The save file: settings, stages beaten, unlocks |
| `extras/desktop/` | The Windows and macOS version (Electron), for Steam |
| `js/notes.js` | Notes while playing: with the cheat code DEV, F2 stops the game and keeps your words, a picture (not when the game was opened by double-click) and what was going on. "Download notes" makes one file; `extras/tools/notes.py` takes it apart |
| `extras/tests/` | Tests: `menus.py`, `skills.py`, `fourth.py`, `soak.py`, `build.py` |
| `extras/promo/` | The Steam pictures, made by `extras/tools/promo/capsules.py` |
| `CLAUDE.md` | What Claude Code reads before it works on the game |
| `js/input.js` | Keyboard and controller, and what each button does |
| `pics/` | The loading picture |
| `sprites/` | The packed sprite files the game loads. Made by `extras/tools/pack.py`: do not edit these |
| `extras/art/` | The master sheets, one labelled PNG per sprite: edit these |
| `extras/tools/` | Scripts, not needed to play |

## Second looks

`extras/tools/r3d/skins.py` holds the "Variant" of every fighter: a copy of his style with other clothes, hair and colours. The poses are the same, and `boxes()` in `build3d.py` copies the body box and the reach from the normal sheet, so nothing about the game changes. Build one with `python3 build3d.py john_v` (from `extras/tools/r3d`), then `python3 extras/tools/pack.py`. The sheets are called `<name>_v`.

Two of them also repaint their effects: `hue()` in `skins.py` turns fire green (`_g`) or gold red (`_r`), `python3 fx3d.py flamejet` makes `flamejet_g` along with `flamejet`. In `js/game.js` `hueOf` does the same to every colour the game paints itself while `DH` is set (`withHue`), and new effects remember the colours of whoever made them (`tinted`, `SH`). `SKINS` says who wears what; a second look is only downloaded once somebody has chosen it.

## Unlocks and the save

Everybody starts with John and Jane in their normal look. The rules are in `js/balance.js` under `unlocks`; `on: false` there opens everything.

- **A fighter** joins when he is beaten as the Mysterious Challenger, on any difficulty. The challenger comes once in every campaign, before one of the stages 2 to 5, and is always somebody who has not joined yet. It is saved at once and stays, even if the campaign is lost later.
- **Jupiter** is never met there. He joins when all eleven others have won the campaign on Normal or Hard.
- **A Variant look** is won by winning the campaign on Hard with that fighter.
- In Local and Online multiplayer both players get what they win together.

`startDuel` picks the challenger, `showUnlocks` plays the scene (the fighter turns a somersault into the dark, then the words), `finish(true)` counts a won campaign.

`js/save.js` keeps one small text with a checksum: settings, who has `joined`, who has `won` on which difficulty, and what has been `shown`. Everything else is worked out from that, so two saves can be merged without losing anything. Progress from before v73 followed other rules and is not taken over; settings and the logbook are.

Runs played in Developer mode unlock nothing. While it is on, Options has two more buttons: play the next unlock scene, delete the progress. ("Delete all save data", which everybody has there, also deletes the settings and the backup: `wipe` in `js/save.js`.) If nobody should be able to use the cheat codes in the finished game, delete them from `CODES` in `js/game.js`.

## Letters, menus and the first picture

- **The letters** are TeX Gyre Pagella Bold (GUST Font License, free for commercial use too), the same in the menus and in the fight. `extras/tools/font/make.py` puts them into `index.html`, so there is no font file to load. The canvas has two or three dots for every pixel of the game (`fitCanvas`), so letters and edges stay sharp on a large screen; a computer that cannot keep up gets fewer.
- **The logo** is `pics/logo.webp`.
- **Names:** the player characters are Fighters, everything they fight is a Frighter. A Frighter that is not a boss is a Frighter minion.
- **The loading picture** is `pics/loading.webp`. After it the logo of the studio (`pics/studio.webp`) stands alone on black for a second. In a browser it ends with "Press any key", because a browser plays no sound before that; the desktop version goes on by itself, and the menu music with it.
- **The fire scene** behind the main menu: `drawCamp` in `js/game.js`, pictures from `extras/tools/r3d/camp.py` in `extras/art/camp`. `EYES` = who is watching, and from where.
- **The pause picture:** `pauseView`, `renderPaused`. The picture moves in on the fighter, and everything stands still.

## Desktop version for Steam

Needs Node.js. In `extras/desktop/`, once: `npm install`. Then

- `npm start` plays it in its own window (F11 = full screen)
- `npm run win` makes `extras/desktop/build/win-unpacked/`, the folder to upload as the Windows depot
- `npm run mac` makes the macOS app (run it on a Mac; Steam wants it signed and notarized with an Apple developer account)

All three take the published game from `extras/release/`, so run `python3 extras/tools/release.py` first.

The save is a real file there: `%APPDATA%\Fighters vs Frighters\saves\save.json` on Windows, `~/Library/Application Support/Fighters vs Frighters/saves/save.json` on macOS. `extras/desktop/savefile.js` writes it so that a crash in the middle never costs more than the last change. For Steam Cloud no code is needed, only these settings in Steamworks (Steam Auto-Cloud): root path `WinAppDataRoaming`, subdirectory `Fighters vs Frighters/saves`, pattern `save.json`, all systems, and a root override for macOS from `WinAppDataRoaming` to `MacAppSupport`. Check them against Valve's current documentation when you set them up.

Not done yet: Steam achievements and the Steam overlay, an icon in Windows and Mac format.

## Changing things

- **Numbers:** `js/balance.js`, then refresh. `node extras/tools/balance_bot.js jane` plays a whole run without graphics and prints how many lives it used. One run varies a lot: compare averages of 50 or more. In v59 a run on Normal costs every fighter between 10 and 13 lives, 11 to 12 on average. The bot blocks about a third of the blows it reacts to (`BLOCK`), uses the recovery attack more often than not (`RISE`) and both Special attacks (`SPEC=0` = none).
- **The balance of Versus:** `js/versus.js`, then refresh. `power` is one dial for all the damage a fighter does. `node extras/tools/versus_sim.js 100 normal` lets everybody play everybody 100 rounds without graphics and prints the results.
- **A sprite:** open its sheet in `extras/art/`, paint inside the magenta boxes, save at the same size, run `python3 extras/tools/pack.py` (needs Python with Pillow). The yellow ticks mark the feet line and the body centre. Frame counts and speeds are in the `.json` next to each sheet.
- **A 3D model** (needs numpy, scipy, opencv and g++): `extras/tools/r3d/sdf.cpp` = the shapes, their light and the patterns on them (cloth, leather, fur, metal ...; compiled by itself the first time), `finish.py` = which material has which pattern, and the creases, seams, fingers and wounds on the bodies, `extras/tools/r3d/hd.py` = the renderer that turns a posed model into clean pixels, `hdface.py` = glowing eyes, `faces.py` = heads, eyes, noses and mouths of the Fighters (one line of numbers for each of them), `extras/tools/r3d/styles.py` = colours and outfits, `heads.py` / `outfits.py` = the parts, `moves.py` / `attacks.py` / `poses.py` = poses, `jerome.py` = Jerome's book and poses, and the angels, `juno.py` = Juno's kunai, shuriken and poses, `jracula.py` = Jracula's poses and the `drained` pose of every minion, `bosses.py` = the Grave Giant's coffin, the Pharaoh's ankh, their poses and the old man of Stage 3, `creatures.py` = everything that is not a person, `enrage.py` = the bosses' second special moves, `fx3d.py` = effects, `waves.py` = the tidal wave and Jragon's lava wave (14 bands across the street, 8 frames), `props3d.py` / `stages.py` = scenery.
  Run `python3 extras/tools/r3d/build3d.py jane`, `python3 extras/tools/r3d/fx3d.py flame` or `python3 extras/tools/r3d/stages.py 3`, then `python3 extras/tools/pack.py`. This overwrites paint on those sheets. `python3 extras/tools/r3d/audit.py` checks every arm in every frame. `python3 extras/tools/r3d/joints.py [names]` lists the frames in which a joint is bent further than a body allows; `joint`, `bend` and `leg_` in `cast.py` keep arms and legs within those limits. Every sheet is drawn twice: `<name>` with the pictures the game counts in, `<name>_half` with one more between each two of them (a pose can be asked for at 3.5: `between` in `moves.py`). The rules of the game only know the whole ones.
- **Remaking a character in Blender:** `extras/REMAKE_GUIDE.md`, from the first look to the tests.
- **The Fighters in Blender** (all twelve with their other forms; the Variants `_v` and Jerome's angels are still drawn the older way): `heroes3d.py` = the models, what they carry (`carry()`, `WEP`) and what they throw (`p_kunai`, `p_kunaiground`, `p_anchor`), `fighterrows.py` = rows, colours, faces, which pictures leave a blur, `heropose.py` = the joints of the older poses (`moves.py` and so on), which the new model takes over, `oldpix.py` = from render to pixels. Look with `bash extras/tools/r3d/see.sh --anim /tmp/a.png 1 john:melee`, put into the game with `put.sh john john_gold john_free` after all rows are drawn. `build3d.py` leaves them alone.
- **The bosses** (all 13 of the stages and the four monsters of the Road; needs Blender 4.5 in `~/blender`): `bosses3d.py`, `bosses3d_b.py`, `_c.py`, `_d.py` in `extras/tools/r3d` = the models, `bosses3d_e.py` = what they throw and drop, `bossanim.py` = every move, `bossrows.py` = rows, colours, hitboxes (`INFO`), `bosspix.py` = the way from the render to the pixels. `python3 extras/tools/r3d/bosspix.py --anim /tmp/a.png 1 witch:pour jack:swing:1,3` draws some pictures and shows them (`FAST=1` for a quick look, `FILL=1` draws only what is missing, `PROCS` = how many at once), `--make witch` writes her sheet into `extras/art/enemies`, `--props` what flies and falls into `extras/art/effects`, `--marks witch:pour` prints where hands, mouths and lips are. Then `pack.py`. The older programs for these bosses (`build3d.py zombie_boss` and so on) would overwrite the new sheets. The Count's bat is still drawn the old way.
- **Hands, skin and falls:** `extras/tools/r3d/bosshands.py` = the bosses' jointed hands (`gf` / `gn` in a pose curl the far / near hand, `sf` / `sn` spread the fingers), `detail.py` = scales, veins, folds, wrinkles, trim on the big bosses. How fighters and enemies fall is in `moves.py`: `KNOCK` (knocked down and up again), `DEAD` (beaten) and `DEATH` (enemies, eight pictures); creatures: `FALL` in `creatures.py`.
- **A sound:** the `SFX` list in `js/audio.js`. `LEVEL` scales live synthesis. Packed takes are levelled offline in `extras/tools/grave_audio.py` and `extras/tools/sound_effects.py`. Run `python extras/tools/review_audio.py` last to apply the reviewed sound changes. See `extras/AUDIO_CREDITS.md` for rendering and checks. Which attack plays what: `SWINGS`, `meleeHit` and `BLOWS` in `js/game.js`. What a Frighter is made of (the sound under every blow): `MADE`; what his blow sounds like on a Fighter: `LAND`.
- **The voice of a Fighter:** he only shouts in his Ultimate: `cryJohn`, `cryJane` and so on in `js/audio.js`. The game calls `cry()` for the Fighter whose turn it is.

## Publishing

`python3 extras/tools/release.py` writes `extras/release/`: `index.html`, one minified `game.js`, the sprites, sound packs, icons, loading picture and PeerJS. Zip the contents of that folder and upload the zip (itch.io: kind of project = HTML, viewport 960 x 540, tick "mobile friendly" and "fullscreen button").
`fighters-vs-frighters.zip` is exactly that zip, ready to upload.
