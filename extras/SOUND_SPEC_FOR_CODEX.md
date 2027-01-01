# Handover for Codex: how every sound effect should sound

You are making the sound effects of **Fighters vs Frighters**. This document says, for every non-music sound: its name in the code, when the game plays it, how long it should be and how it should sound. It replaces the sound descriptions in `SOUND_HANDOVER.md` (an older brief, written before there were any sound files). **Leave all music alone.**

Read this whole first part before you make anything. Then do one group at a time, let the owner listen, and only then go on. The owner is not a programmer: talk in short, plain sentences about what they will hear.

## The game

A cartoon pixel-art horror side-scrolling beat 'em up. The player (a **Fighter**, one of twelve) walks from left to right along a street at night and beats up **Frighters**: zombies, mummies, skeletons, vampires, pirates, demons, a possessed doll. Every stage has three waves and a boss. Think of a Halloween cartoon with real weight behind the blows: spooky, playful, punchy.

## Rules for every sound

1. **It is an action, not a melody.** A swing is air and material, a hit is a thud, a crack or a slice. Only magic, rewards and menus may have notes, and they stay short.
2. **No realistic gore.** Wet sounds are comic slop, never butchery.
3. **Nothing chiptune, nothing sci-fi**, unless an entry asks for it. The weapons are steel, wood, leather, rope, paper and glass.
4. **It is heard hundreds of times.** No piercing highs, no long ringing tails on anything frequent. Twenty Frighters can be on the screen.
5. **Starts at once.** Less than 5 ms of silence in front. Anything that belongs to a button press has its loud part within 60 ms. The exceptions say "swells".
6. **Weight tells the story.** Small and fast = short and high. Big and slow = longer, lower, with a little air before it. Bosses are the lowest things in the game.
7. **No spoken words and no imitation of a real voice.** Fighters shout only for their Ultimate. Bosses grumble in the rhythm of their speech bubble.
8. **Original only.** Nothing that sounds like another game or film. Only material the owner may sell; note tools and sources in `extras/AUDIO_CREDITS.md`. Ask before anything that costs money.

## How the game plays them (this changes how you must record)

- **Layers.** One hit is usually three sounds at once: the **swing** (weapon through air), the **impact** (what the weapon does when it lands) and the **material** (`on...`, what the Frighter is made of). The last swing or blow of a combo adds `heft` or `heavyHit`. So: a swing contains **no** impact, an impact contains **no** swing and little of the victim, a material sound is soft and short and contains **no** weapon.
- **Pitch.** The game plays one file at other speeds: lower for big or boss Frighters (down to about 0.5×), higher for small ones (up to 2×), and 0.93–1.07× at random every time. Record at the normal pitch and make sure the file still works slowed down and sped up. Entries marked **fixed pitch** get no random change.
- **Loudness is inside your file.** The game does not balance recordings for you. Keep one consistent level per kind: every take must measure RMS between −25 and −12 dBFS over the whole clip with peaks below 0 dBFS (aim around −3). Order, loudest first: Ultimates and boss moments, heavy impacts, normal impacts and voices, swings, material layers / footsteps / menu clicks.
- **Repeats.** The same name within 45 ms is played once, and at most about 14 sounds run at once. Two takes per sound (three for the very frequent ones is welcome); the game never plays the same take twice in a row. The takes must be clearly siblings: same sound, small differences.
- **Reuse.** One name often serves several characters, at different speeds. Make the sound that fits **all** the uses listed.

## How to put your sounds into the game

- The files the game reads are `sounds/effects.js` and `sounds/ensemble.js`. Each is one line: `document.currentScript.bank={"name":["<base64 WAV>","<base64 WAV>"], ...};`
- Every take is a **mono, 24 kHz, 16-bit PCM WAV**, base64 encoded. 2 or 3 takes per name.
- **Replace only the entries you made, in the file where that name already is** (each entry below says which: `effects` or `ensemble`). Keep all other entries exactly as they are. Never rename or delete a name.
- Keep both folders' total under 48 MB. Keep your full-quality originals outside the published folders.
- **Do not run `extras/tools/sound_effects.py`, `review_audio.py`, `grave_audio.py` or `stage_music.py`.** They rebuild the old, earlier sounds and would overwrite the current ones.
- Do not change `js/audio.js` or `js/game.js`.
- Check with `python3 extras/tests/audio_levels.py` (needs Python with NumPy and bpy) and `python3 extras/tests/build.py`, then listen in `extras/Sound-Preview.html` (double-click) and in the game.
- Finish: raise `GAME_VERSION` in `js/game.js`, write what changed at the top of `extras/CHANGELOG.md`, update `extras/AUDIO_CREDITS.md`, commit with one plain sentence. **Do not push.**

## Order of work

1. Material layers, impacts and John (heard constantly).
2. The other eleven Fighters.
3. Bosses: entrances, voices, attacks, deaths.
4. Frighter minions, the road, menus and rewards.

## How to read an entry

> **`name`** · target length · which file · (fixed pitch)
> *Plays:* when, and what is on screen.
> *Sound:* what it must be like, and what it must not be.

A length is a target, about ±20 %. "Perk cue" means it also plays, a bit higher and quieter, when a perk of that kind is picked, so it must still make sense as a short reward flourish.


## 1. Material layers: what a blow lands on

Played softly **under** the weapon's impact sound, on every hit by hand. All of them: very short, quiet, dry, no weapon in it, first to be dropped when much is going on. They must be told apart by material alone.

**`onFlesh`** · 0.15 s · effects  
*Plays:* A hit on any ordinary Frighter (zombies, wolves, vampires, demons, angels) and on the other player in Versus. The most heard sound in the game.  
*Sound:* A soft, dense, low thud, like a fist on a sack of meal. Almost no highs. Not wet, no slap, no crunch.

**`onBone`** · 0.2 s · ensemble  
*Plays:* A hit on a Skeleton Warrior, Skeleton Archer or Death.  
*Sound:* Dry hollow clatter: two or three quick knocks of old bone, like wooden dice and hollow sticks. Mid-high, no ring. Lighter and drier than `onWood`.

**`onMetal`** · 0.25 s · ensemble  
*Plays:* A hit on Possessed Armour, the Baron or the Tesla Zombie.  
*Sound:* A dull clank on thick iron plate with a very short ring. Darker than a sword parry (`guard`), much shorter than `clank`.

**`onStone`** · 0.2 s · ensemble  
*Plays:* A hit on the Gargoyle, Magma Crawler or Barnacle Brute.  
*Sound:* A hard, short knock on rock with two or three crumbs falling. No ring at all.

**`onWood`** · 0.1 s · ensemble  
*Plays:* A hit on the Possessed Doll, Jack in the Box or Living Stump.  
*Sound:* A warm hollow "tock", like knuckles on a wooden box. Not a crack, nothing breaks.

**`onSlime`** · 0.25 s · ensemble  
*Plays:* A hit on slimes, the Mutant, Flying Horror, Flying Octopus, Drowned Dreamer, toad and swamp Lurkers.  
*Sound:* A comic wet splotch, like a hand in thick mud, with a tiny suck afterwards. Playful, not disgusting, not a water splash.

**`onCloth`** · 0.25 s · ensemble  
*Plays:* A hit on mummies, Pharaohs, the Scarecrow Stalker, Haunted Farmer and Jack the Reaper. Also when the ball of the road hits somebody.  
*Sound:* A muffled "fwup" on dry linen and straw, a little dust. No snap, no tear.

**`onGhost`** · 0.3 s · ensemble  
*Plays:* A hit on ghosts, spectres, Onryo, Crawling Child, Lantern Ghost and choirboys.  
*Sound:* An airy, hollow "hoo-fff": the blow goes into cold smoke. Soft attack, short whisper tail. No scream, no bell.

**`onScale`** · 0.2 s · ensemble  
*Plays:* A hit on the Infernal Drake, Giant Spider and Jorogumo.  
*Sound:* A tough, tight "thk" on thick hide or shell, slightly clicky. Harder than flesh, no metal ring.


## 2. Weight and impacts (what a weapon does when it lands)

Short, punchy, fast attack, solid low end, almost no tail. Each impact belongs to one kind of weapon and must be recognisable without looking.

**`heavyHit`** · 0.3 s · effects  
*Plays:* Under the last blow of a combo, by anybody.  
*Sound:* Only weight: a deep, short body thump that makes the blow feel final. No material, no crack, no boom.

**`heft`** · 0.3 s · effects  
*Plays:* Under the last swing of a combo (heavy weapons and the Werewolf).  
*Sound:* A low push of air, the body behind the swing. Swells for 70 ms. No impact.

**`hit`** · 0.2 s · effects  
*Plays:* Fallback impact when nothing more specific fits; also the test sound when the volume slider is moved.  
*Sound:* A neutral, friendly medium smack-thud. Pleasant to hear on its own.

**`thump`** · 0.2 s · effects  
*Plays:* Knee in a grab, a thrown body crashing into others, Ravage and broom passes, Jack in the Box landing, the Brute's ram hitting a wall, Fighters' victory poses.  
*Sound:* A body-on-body bump: round, mid-low, no edge. Softer than `heavyHit`, no slap.

**`cut`** · 0.25 s · effects  
*Plays:* John's sword hitting (all sword blows, Whirlwind, flying sword); also when you are struck by a sword, sabre, scythe or katana.  
*Sound:* A clean, quick steel slice with a thud under it: "shk-tk". Confident. No long ring, no wet tearing.

**`skillCut`** · 0.25 s · effects  
*Plays:* Small flying blades from skills (extra blade waves) hitting.  
*Sound:* A lighter, thinner, quicker `cut`, as several can land in a row.

**`crack`** · 0.25 s · ensemble  
*Plays:* Jane's rifle butt hitting.  
*Sound:* Solid wooden rifle stock on a skull: a hard "krak" with a low knock. Woodier and heavier than `thunk`.

**`staffHit`** · 0.2 s · ensemble  
*Plays:* Jones's staff hitting.  
*Sound:* A thick wooden staff: deep "tok" with body and the faintest glassy magic glint. No big chime.

**`bookThud`** · 0.25 s · ensemble  
*Plays:* Jerome's great book landing.  
*Sound:* A huge old leather book slammed flat: "whump" with a puff of pages. Dull and heavy, no crack, no bell.

**`rake`** · 0.25 s · ensemble  
*Plays:* Jracula's claws hitting; also you being clawed by a monkey-sized or cold claw.  
*Sound:* Two or three very quick thin scratches through cloth and skin. Dry, sharp, little bass. Lighter than `maul`.

**`maul`** · 0.3 s · ensemble  
*Plays:* Jaggy's claws hitting; you being hit by a big claw.  
*Sound:* Three fat, rough rips with an animal thud. Heavier and rougher than `rake`.

**`wolfStab`** · 0.3 s · ensemble  
*Plays:* Jaggy's blows as Werewolf; you being struck by a werewolf.  
*Sound:* Deep claws driven in: a punchy "shunk" with rough weight. Bigger than `maul`.

**`clawHit`** · 0.3 s · ensemble  
*Plays:* You being struck by a vampire, monkey or Lantern Ghost.  
*Sound:* A sharp, mean scratch with a small thud, high and quick.

**`ripHit`** · 0.35 s · ensemble  
*Plays:* You being struck by the clown or a Lurker; also the moment a bleed from Jaggy's claws tears open.  
*Sound:* A nasty but cartoonish rip: cloth and claw, drawn out a little more than `rake`.

**`chop`** · 0.3 s · ensemble  
*Plays:* Jragon's axe hitting; you being struck by a bone or axe.  
*Sound:* A heavy axe bite: low "chunk" with a short dull iron note. The heaviest hand weapon after the anchor.

**`rootChop`** · 0.3 s · ensemble  
*Plays:* A held-fast root being hacked; part of Jragon's lava slam.  
*Sound:* Axe into a green, fibrous root: a woody "chk" with a snap of fibres. Less metal than `chop`.

**`nick`** · 0.18 s · ensemble  
*Plays:* Juno's kunai hitting; the leaves of Jones's Nature shield.  
*Sound:* Tiny, very sharp, very short "tik-sht". The smallest cut in the game, as six come in a row.

**`pierce`** · 0.25 s · ensemble  
*Plays:* Jacques's rapier or a spear thrust going in.  
*Sound:* A needle-quick stab: sharp tick, then a short soft "thk". No slicing movement.

**`hookPierce`** · 0.3 s · ensemble  
*Plays:* Jacques's anchor hook running a Frighter through; Jorogumo's legs stabbing you.  
*Sound:* A heavier stab with a hooked iron catch: "chunk-k".

**`bladeStab`** · 0.3 s · ensemble  
*Plays:* Jack's long claw arm or Death's scythe catching hold.  
*Sound:* A blade sinking in and holding: sharp entry, low heavy stop, a little scrape.

**`impale`** · 0.35 s · ensemble  
*Plays:* A great sword falling from the sky and sticking in the street (Shinigami), and Death Touch.  
*Sound:* Big steel into cobbles and flesh: "SHNK" with deep thud and a short quivering ring.

**`smack`** · 0.18 s · ensemble  
*Plays:* Jasper's clipboard hitting.  
*Sound:* A flat comic slap of a thin wooden board: "pap!". Bright and light.

**`till`** · 0.25 s · ensemble  
*Plays:* Jackson's hoe hitting.  
*Sound:* An iron hoe blade into hard soil: "chk-tunk", a few crumbs. Earthy, less sharp than `cut`.

**`lashHit`** · 0.18 s · ensemble  
*Plays:* The tip of Jackson's lasso hitting.  
*Sound:* A rope-end crack on leather: very short, bright "tchak".

**`anchorHit`** · 0.4 s · ensemble  
*Plays:* Jacques's anchor striking somebody.  
*Sound:* Enormous old iron on a body: deep "KLONG" with a short rusty ring. The heaviest hit a Fighter has.

**`blunt`** · 0.2 s · effects  
*Plays:* Bare fists of John (while his sword is away); you being punched by a zombie or hit by wood.  
*Sound:* A dull, round punch. Comic "boff".

**`bluntBig`** · 0.35 s · effects  
*Plays:* You being hit by a giant's blow (Grave Giant, Brute, Fallen Deity, the Professor's Monster).  
*Sound:* A very deep, crushing body blow with a short rumble. Makes the player wince.

**`slap`** · 0.2 s · ensemble  
*Plays:* You being hit by a mummy's wrapping, straw arms or a tentacle.  
*Sound:* A big flat wet-cloth slap. Sharp at the front, soft behind.

**`fang`** · 0.25 s · ensemble  
*Plays:* You being bitten (hound, toad, magma crawler, jack in the box).  
*Sound:* Jaws snapping shut: two close teeth clacks with a small crunch. No growl.

**`emberHit`** · 0.4 s · ensemble  
*Plays:* A Jragon fireball or fire flask exploding onto a Frighter.  
*Sound:* A fiery "whumpf": low pop with crackling sparks behind. Smaller than `blast`.

**`petBite`** · 0.25 s · ensemble  
*Plays:* Jaggy's wolves (or a dog companion) biting a Frighter.  
*Sound:* A quick animal snap with a tiny snarl breath. Lighter than `fang`.

**`burn`** · 0.3 s · ensemble  
*Plays:* Fire touching somebody: burning ground, beams, fire stacks.  
*Sound:* A short sizzle-hiss with two crackles. Quiet; it repeats.

**`hammerHit`** · 0.25 s · ensemble  
*Plays:* The hammer perk striking.  
*Sound:* A small blacksmith's hammer: bright "tink-thud". Perk cue.

**`holyhit`** · 0.4 s · ensemble  
*Plays:* Anything holy landing: Jerome's chant, beam, bolts, the angels' swords, judgement.  
*Sound:* A soft golden "shing-pum": warm bell over a gentle thud. Short, not a full chime like `holy`.

**`thunk`** · 0.2 s · effects  
*Plays:* A crossbow bolt or arrow sticking into somebody.  
*Sound:* "Thwok": dry, short wooden stick. No ring.

**`pock`** · 0.15 s · ensemble  
*Plays:* A bullet hitting.  
*Sound:* A tiny sharp "pok" on the target. No gunshot in it.

**`starHit`** · 0.2 s · ensemble  
*Plays:* A shuriken or thrown star hitting.  
*Sound:* Bright little metal "tsik!" with a tiny ting.

**`dartHit`** · 0.25 s · ensemble  
*Plays:* Juno's blow dart, or poison, sticking in.  
*Sound:* A tiny prick followed by a faint fizzing seep.

**`labHit`** · 0.3 s · ensemble  
*Plays:* A piece of Jasper's lab junk hitting somebody.  
*Sound:* A small clatter-knock: tin, wood and a bit of glass, not breaking.

**`rockHit`** · 0.4 s · effects  
*Plays:* A thrown rock, bone or crockery landing; also in Jackson's victory pose (hoe into the ground).  
*Sound:* A stone thumping down with gravel scattering.

**`ricochet`** · 0.25 s · ensemble  
*Plays:* A shot glancing off something it cannot pierce (a shield or claw), and the comic "ding" on the road.  
*Sound:* A bright whining "pi-ting-eeow" off metal, falling in pitch.

**`clink`** · 0.2 s · ensemble  
*Plays:* A blow bouncing off armour or stone; glass or a bottle knocked; a thrown piece of Jasper's or Jacques's glint; a goblet.  
*Sound:* A clean small "tink" of glass or metal. Light, friendly.


## 3. Guard, critical hit, body movements (all Fighters)

**`guard`** · 0.25 s · effects  
*Plays:* Blocking with a weapon that rings (John, Jane, Jones, Juno, Jragon, Jacques, Jackson, Jupiter). Perk cue.  
*Sound:* A firm parry: metal-and-wood "KANG" with a short bright ring and a low knock. Clearly means "safe".

**`guardSoft`** · 0.2 s · effects  
*Plays:* Blocking with book, claws, cloak or clipboard (Jerome, Jaggy, Jracula, Jasper); a grab being shaken off.  
*Sound:* A dull padded "thup" with no ring at all.

**`crit`** · 0.6 s · effects  
*Plays:* A critical hit, sometimes a revival moment. Rare and special.  
*Sound:* The juiciest sound of the game: sharp crack, deep boom and one bright bright "shing" tail. Still under a second.

**`hurt`** · 0.2 s · effects  
*Plays:* Under the impact whenever the Fighter takes damage (quiet).  
*Sound:* A short, low, wordless "oof" of breath and body that fits men and women. Not a scream.

**`step`** · 0.15 s · ensemble  
*Plays:* Footsteps of Fighters (very quiet) and of walking Frighters (quieter, slower for bosses).  
*Sound:* One soft shoe on a cobbled road. Dry, tiny, no click.

**`breath`** · 0.5 s · ensemble  
*Plays:* The Possessed Doll drawing breath to blow out gas.  
*Sound:* A creaky, hollow intake of air through a wooden chest.

**`jump`** · 0.2 s · effects · fixed pitch  
*Plays:* Jump, double jump (higher each time). Fixed pitch.  
*Sound:* A light cloth-and-effort "fwip" rising a little. Bouncy, not an arcade beep.

**`leap`** · 0.25 s · effects  
*Plays:* Dash, dash jump, big hops of Frighters.  
*Sound:* A fast, airy whoosh of a body moving. Neutral, no blade.

**`fall`** · 0.35 s · effects  
*Plays:* A Fighter or a juggled Frighter hitting the ground.  
*Sound:* A body landing on the road: thud and a puff of dust.

**`die`** · 0.35 s · effects  
*Plays:* Any Frighter minion dying (low for big, high for small). Very frequent.  
*Sound:* A comic deflating "uh-pff": short falling groan-breath and a soft collapse. Never sad or grisly.

**`empty`** · 0.15 s · effects · fixed pitch  
*Plays:* Button pressed with no ammo, energy or health left; something locked; code refused. Fixed pitch.  
*Sound:* A dry double-dull "tk-tk", like an empty trigger. Says "no" without punishing.

**`dodge`** · 0.3 s · ensemble  
*Plays:* An evade perk makes a blow miss. Perk cue.  
*Sound:* A quick silky swish with a tiny high glint.


## 4. Grabbing and throwing

**`grabReach`** · 0.2 s · effects  
*Plays:* The free hand reaching out to grab.  
*Sound:* A short cloth swipe, quieter than any weapon.

**`grabHold`** · 0.2 s · effects  
*Plays:* The hand closes on somebody; also the start of a throw.  
*Sound:* A solid catch: leather grip slap and a small grunt of cloth.

**`throwBody`** · 0.3 s · effects  
*Plays:* A held Frighter is thrown; the ball of the road is kicked back.  
*Sound:* A heavy, low whoosh of a whole body flying.

**`grab`** · 0.3 s · effects  
*Plays:* Something grabs YOU or pulls a Frighter (tongue, bandage, long arm, a helping hand).  
*Sound:* A springy, creepy "fwip-tug": something snaps tight. Slight rising squeak.


## 5. John (swordsman: sword and crossbow)

**`bladeAir`** · 0.25 s · ensemble  
*Plays:* Blows 1 and 2 of his sword combo. Very frequent.  
*Sound:* A clean, medium-high sword swish. Only air and a hint of steel. No ring, no impact.

**`bladeWide`** · 0.3 s · ensemble  
*Plays:* Blow 3 of the combo and each turn of the Whirlwind slash (rising in pitch).  
*Sound:* A wider, longer, lower sword sweep with a bright edge.

**`bladeDive`** · 0.3 s · ensemble  
*Plays:* His dash lunge.  
*Sound:* Steel cutting air while rushing forward: a narrow, fast, falling-to-rising "ssshht".

**`airPunch`** · 0.3 s · ensemble  
*Plays:* While John's sword is away (thrown): his three bare-fist swings.  
*Sound:* A quick, dry swish of a fist and sleeve. No steel at all.

**`swordThrow`** · 0.35 s · effects  
*Plays:* Sword Boomerang: the sword leaves his hand (higher during Sword Flurry).  
*Sound:* An effortful heave and the first strong spin: "hwup-whoom".

**`swordSpin`** · 0.25 s · effects  
*Plays:* Every 0.18 s while the thrown sword flies flat like a frisbee.  
*Sound:* ONE soft revolution "whuv". It is repeated into a rotating whirr, so: no sharp start, no tail, quiet, seamless when repeated.

**`swordCatch`** · 0.25 s · effects  
*Plays:* The sword comes back into his hand.  
*Sound:* A neat steel-into-leather-grip "tshk-ting". Satisfying.

**`unsheathe`** · 0.45 s · effects  
*Plays:* John draws his blade (Sword Flurry, victory), Jane-free blade perks, Shinigami and Baron drawing. Perk cue for sword perks.  
*Sound:* A long ringing draw from the scabbard: scrape then "shiiing". Swells for 0.2 s.

**`flurry`** · 0.25 s · effects  
*Plays:* A flying blade of Sword Flurry passing; the Shinigami's rapid cuts. Comes in bursts.  
*Sound:* Very short, thin "fsst" with a glint. Quiet, no body.

**`crossbow`** · 0.3 s · effects  
*Plays:* John fires a bolt.  
*Sound:* String "thwang" and wooden trigger clack, then the bolt hissing off. No gunshot.

**`special`** · 0.6 s · effects · fixed pitch  
*Plays:* The moment the Ultimate of John, Jane, Jacques or Jragon starts (under the shout). Fixed pitch.  
*Sound:* A short heroic surge: rising warm swell with a hit on top. Not a long fanfare, leave room for the shout.

**`cryJohn`** · 0.7 s · effects · fixed pitch  
*Plays:* His Ultimate. Fixed pitch.  
*Sound:* A grown man's determined battle shout, "hraa-AH!", mid-low, bearded. No words.


## 6. Jane (demon hunter: rifle)

**`rifleAir`** · 0.3 s · ensemble  
*Plays:* Her three rifle-butt swings, the start of her spinning kick, victory twirl.  
*Sound:* A heavy long rifle swung like a club: deeper, woodier whoosh than a sword, a small rattle of sling and metal.

**`rifleSwing`** · 0.3 s · ensemble  
*Plays:* A rifle-like thing twirled in victory poses (Jacques, Jackson).  
*Sound:* A short medium swish with a wooden clack.

**`rifle`** · 0.4 s · ensemble  
*Plays:* Each rifle shot (also a small extra shot from a perk).  
*Sound:* A crisp, punchy old rifle crack with a short street echo. Big but not painful.

**`machinegun`** · 0.15 s · ensemble  
*Plays:* Each shot during Golden Gun, many a second.  
*Sound:* Very short, tight, dry "tak" with low punch. No echo, or it turns to mush.

**`lever`** · 0.4 s · ensemble  
*Plays:* Golden Gun starts: she racks the rifle. Perk cue for gun perks.  
*Sound:* A lever-action being worked: "ka-CHAK-chk". Dry metal.

**`grenade`** · 0.35 s · ensemble  
*Plays:* She throws a grenade.  
*Sound:* Pin "ting", then the lob through the air. No explosion.

**`slide`** · 0.35 s · ensemble  
*Plays:* Her dash: sliding in boot first.  
*Sound:* Leather and grit scraping along cobbles.

**`deepKick`** · 0.3 s · ensemble  
*Plays:* Her slide kick and spinning kick hitting.  
*Sound:* A hard boot thud with a deep bottom. Rounder and deeper than `crack`.

**`kickwhirl`** · 0.3 s · ensemble  
*Plays:* Each turn of her spinning kick (rising in pitch).  
*Sound:* A fat circular leg "whoomp" through air.

**`cryJane`** · 0.5 s · ensemble · fixed pitch  
*Plays:* Her Ultimate. Fixed pitch.  
*Sound:* A woman's short, sharp, tough "HYAH!". No words.


## 7. Jones (sorcerer: staff and gauntlet)

**`staff`** · 0.3 s · ensemble  
*Plays:* Staff blows 1 and 2, higher/lower.  
*Sound:* A long wooden staff whooshing, with the faintest magical shimmer.

**`staffBig`** · 0.35 s · ensemble  
*Plays:* His third staff blow.  
*Sound:* Same, bigger, lower, the shimmer a bit stronger.

**`bolt`** · 0.3 s · ensemble  
*Plays:* His ranged Energy bolt leaving; also the angels' and skills' bolts.  
*Sound:* A short zappy "fwee-oom" of magic, rounded, not a laser gun.

**`fizz`** · 0.3 s · ensemble  
*Plays:* A magic bolt, Spell Sword, frost, chain spark or ink burst dissolving on somebody.  
*Sound:* A soft sparkling "pssht-tink" pop. Small.

**`palm`** · 0.35 s · ensemble  
*Plays:* Gauntlet dash punch; Tornado blast release.  
*Sound:* A blast of compressed magic air out of a metal glove: "FOOM" with a glow.

**`skyStrike`** · 0.4 s · ensemble  
*Plays:* His Lightning Special: the gauntlet hits the ground.  
*Sound:* A tight crackling electric burst close by. Thinner than real thunder (`strike`).

**`cast`** · 0.6 s · ensemble  
*Plays:* He casts a spell (ranged tornado start; Fireball, others); also the stranger on the road blessing you, and the default perk cue.  
*Sound:* A rising magical swirl, airy with a soft chime at the top. Mysterious, friendly.

**`energySword`** · 0.5 s · ensemble  
*Plays:* Spell Sword swings (three pitches), and its start.  
*Sound:* A humming magic blade sweeping: warm electric whoosh. Original; must not resemble any film's light blade.

**`fireball`** · 0.8 s · ensemble  
*Plays:* Jones's or Jragon's fireball fired; bosses breathing fire; fire spin; flamethrower burst.  
*Sound:* A rolling "WHOOOF" of flame with a low roar and crackle. Short attack, medium tail.

**`blizzard`** · 1.5 s · ensemble  
*Plays:* Blizzard spell: everything on screen freezes over.  
*Sound:* A swelling icy wind with glittering crystals. Cold and wide.

**`frost`** · 0.4 s · ensemble  
*Plays:* Each tick while the blizzard bites; frost perk. Perk cue.  
*Sound:* A tiny crackle of ice forming, a glassy tick. Quiet.

**`earthRoll`** · 1.2 s · ensemble  
*Plays:* Earthquake spell.  
*Sound:* A deep rolling rumble under the street with stones clattering. Long and low.

**`nature`** · 0.9 s · ensemble  
*Plays:* Nature shield spell; the stranger's blessing.  
*Sound:* Leaves whirling up with a warm wooden-flute-and-chime breath.

**`tornado`** · 0.9 s · ensemble  
*Plays:* Tornado blast travelling.  
*Sound:* A howling twist of wind, rising then gone.

**`gustHit`** · 0.3 s · ensemble  
*Plays:* Wind hitting somebody (tornado, wolf howl).  
*Sound:* A fat puff of air slamming: "bwuff".

**`ray`** · 0.9 s · ensemble  
*Plays:* Arcane laser (and the Fallen Deity's and Reaper-like beams).  
*Sound:* A dense magic beam: sharp onset, thick humming body, falling away.

**`lightbeam`** · 0.8 s · ensemble  
*Plays:* Jerome's Holy Beam; a bright layer under the Arcane laser.  
*Sound:* A clean, radiant "AAAAH-shhh" of light: choir-like shimmer without voices.

**`cryJones`** · 0.7 s · ensemble · fixed pitch  
*Plays:* His Ultimate. Fixed pitch.  
*Sound:* An older scholar's rising incantation shout, "ahh-ZOH!", resonant, slight echo. Invented syllables only.


## 8. Jaggy (wolf man: claws and wolves)

**`claw`** · 0.3 s · ensemble  
*Plays:* His claw swings; Jracula-like skill swipes; his victory swipe. Perk cue for claw perks.  
*Sound:* Three thin air-slices close together: "fffsht". No impact.

**`clawBig`** · 0.35 s · ensemble  
*Plays:* Werewolf-form swings; big claws of werewolves, the Drake, the clown, Gargoyle and Lurker.  
*Sound:* The same, larger, lower, rougher, with an animal rush.

**`pounce`** · 0.3 s · ensemble  
*Plays:* His dash pounce and Ravage leap; beasts and hounds leaping.  
*Sound:* A powerful springing whoosh with a low throaty grunt.

**`charge`** · 0.4 s · ensemble  
*Plays:* Jragon's shoulder charge and similar rushes.  
*Sound:* Heavy galloping steps and a roaring rush of weight. Swells.

**`wolfCommand`** · 0.4 s · ensemble  
*Plays:* Ranged button: he whistles a wolf to attack.  
*Sound:* A short, human two-note whistle through fingers, rising. Crisp.

**`packHowl`** · 1.6 s · ensemble  
*Plays:* Jaggy's Ultimate: turning into a werewolf.  
*Sound:* Several wolves howling together, slightly apart in pitch. Wild and proud.

**`wolfhowl`** · 1.5 s · ensemble  
*Plays:* The ghost-wolf perk rises (played high). Fixed feel.  
*Sound:* One single clear wolf howl: up, hold, down, with an echo. Beautiful, ghostly.

**`howl`** · 1.3 s · ensemble  
*Plays:* The Alpha Wolf's and Fallen Deity's great howl moments.  
*Sound:* A huge, deep, menacing howl. Bigger and darker than `wolfhowl`.

**`gale`** · 0.5 s · ensemble  
*Plays:* Wolf's Howl Special (the shout wave) and the Alpha Wolf's claw wave.  
*Sound:* A blast of wind carrying a bark-roar: pushes everything away.

**`cryJaggy`** · 1 s · ensemble · fixed pitch  
*Plays:* His Ultimate start shout. Fixed pitch.  
*Sound:* A wild young man's growl rising into a wolfish "GRRAA-OO". Rough, wordless.


## 9. Jerome (exorcist: a very heavy book)

**`bookAir`** · 0.3 s · ensemble  
*Plays:* His first two book swings.  
*Sound:* A big book swung: dull broad whoosh with pages fluttering.

**`book`** · 0.25 s · ensemble  
*Plays:* A page turning in the Compendium (the book in the main menu); Jones's victory pose.  
*Sound:* A quick paper page turn and a little leather. Light, dry, pleasant to hear many times.

**`bookBig`** · 0.35 s · ensemble  
*Plays:* Jerome's third, overhead swing; the Compendium's cover opening or closing.  
*Sound:* A larger whoosh of a huge book with creaking covers, ending soft. No impact.

**`holybolt`** · 0.5 s · ensemble  
*Plays:* His ranged Holy bolt.  
*Sound:* A small bright bell-like dart of light: "ting-fwoo". Gentle.

**`holy`** · 0.9 s · ensemble  
*Plays:* Judgement, ankh, blessing, angel perks. Perk cue.  
*Sound:* A radiant chord of small bells with a soft burst. Warm, not church-organ heavy.

**`chant`** · 1.1 s · ensemble · fixed pitch  
*Plays:* His Healing chant; Fallen Choirboy and priest-like hymns (some played low or high). Fixed pitch.  
*Sound:* Wordless low male voices, one rising then settling chord. Solemn but quick.

**`faith`** · 0.7 s · ensemble  
*Plays:* His dash charge behind the raised book.  
*Sound:* A determined rush with a warm holy shimmer in it.

**`heaven`** · 1.1 s · ensemble · fixed pitch  
*Plays:* Holy Army Ultimate, angel moments, Fallen Deity scenes, victory. Fixed pitch.  
*Sound:* A short trumpet-like brass-and-choir opening of the skies. Grand, original melody, no words.

**`cryJerome`** · 0.6 s · ensemble · fixed pitch  
*Plays:* His Ultimate. Fixed pitch.  
*Sound:* A stern, booming "HAH-men" feeling without real words: a preacher's short commanding shout.


## 10. Juno (ninja: kunai, shuriken, smoke)

**`kunai`** · 0.18 s · ensemble  
*Plays:* Five of the six cuts of her combo, fast, at changing pitch. Very frequent.  
*Sound:* A tiny, quick, high "sip" of a short blade. Shortest swing in the game.

**`kunaiBig`** · 0.3 s · ensemble  
*Plays:* The last somersault slash and the spinning slash after a teleport.  
*Sound:* A quick double-turn blade whirl with a bright end.

**`starThrow`** · 0.25 s · ensemble  
*Plays:* She throws shuriken (also Steel Ring perk, jester knives, butler cutlery).  
*Sound:* "Fwip-fwip": spinning thin metal leaving a hand.

**`kunaiThrow`** · 0.3 s · ensemble  
*Plays:* Kunai Throw Special.  
*Sound:* A harder, longer throw: a singing blade flying away.

**`kunaiLand`** · 0.25 s · ensemble  
*Plays:* The kunai (or a shuriken) sticks into the ground.  
*Sound:* A sharp "tchk" with a short metal hum.

**`kunaiGrab`** · 0.2 s · ensemble  
*Plays:* She arrives and takes the kunai back.  
*Sound:* A quick "shk-ting" out of wood.

**`blink`** · 0.35 s · ensemble  
*Plays:* She flashes to her kunai.  
*Sound:* A sucking-in then popping-out air whip: "fsWIP". Fast, no sci-fi teleport tone.

**`blowdart`** · 0.25 s · ensemble  
*Plays:* Blow dart Special.  
*Sound:* A short sharp puff through a tube: "pht!".

**`jutsu`** · 0.7 s · ensemble · fixed pitch  
*Plays:* Vanish Ultimate: the hand signs. Fixed pitch.  
*Sound:* Three soft wooden clacks/cloth snaps with a rising breath of energy. Quiet and focused.

**`smoke`** · 0.4 s · ensemble  
*Plays:* Smoke bombs: Murderer's blink, the Count's entrance.  
*Sound:* A soft "POOF" with a hissing cloud.

**`vanishAir`** · 0.4 s · ensemble  
*Plays:* She disappears into smoke and reappears.  
*Sound:* An airy inward swish, a whisper of smoke. Softer than `smoke`.

**`dashcut`** · 0.3 s · ensemble  
*Plays:* Her dash Passing cut.  
*Sound:* One long, very fast blade drawing past: "sssshIING", light.

**`cryJuno`** · 0.45 s · ensemble · fixed pitch  
*Plays:* Her Ultimate. Fixed pitch.  
*Sound:* A young woman's short, controlled, whispery-sharp "HA!". Not the same voice as Jane: breathier and higher.


## 11. Jragon (demon: axe and fire)

**`axe`** · 0.35 s · ensemble  
*Plays:* Axe swings 1 and 2; his fire spin.  
*Sound:* A heavy, low, slow whoosh of a big axe. Audibly heavier than any sword.

**`axeBig`** · 0.45 s · effects  
*Plays:* His third swing, the start of fire spin and Ultimate; giant bones thrown, armour's axe.  
*Sound:* A massive swing with a low groan of iron. Swells for 0.15 s.

**`fireSmall`** · 0.35 s · ensemble  
*Plays:* Fire catching: a Frighter set alight, enemy fire shot, candle and lantern flames. Perk cue for fire.  
*Sound:* A small "fwup" of ignition with crackle.

**`flames`** · 1.1 s · ensemble  
*Plays:* Flames burning big: flame ring, flamethrower ticks, Lava Wave, Drake.  
*Sound:* A thick rushing fire with crackle. Steady body, soft edges, as it repeats.

**`tide`** · 1.4 s · ensemble  
*Plays:* Lava Wave rolling in; also every great wave of water or muck (Drowned Dreamer, Lurker, rain). Played lower or higher.  
*Sound:* A big rushing surge building and breaking. Must work both as lava and as sea: heavy liquid, no seagull or beach feel.

**`cryJragon`** · 0.9 s · ensemble · fixed pitch  
*Plays:* His Ultimate. Fixed pitch.  
*Sound:* A deep demon's roar-shout, "GRAAAH", gravelly, with a little fire in the throat.

**`dragonWin`** · 1 s · ensemble  
*Plays:* His victory pose, three times: fire puffs.  
*Sound:* A short burst of flame breath with a pleased low chuckle-rumble.


## 12. Jracula (count: claws and bats)

**`talon`** · 0.3 s · ensemble  
*Plays:* His claw swings; a crow's talons.  
*Sound:* Long, elegant, thin slashes with a silky edge. Finer than `claw`.

**`cloak`** · 0.35 s · ensemble  
*Plays:* His cape: vanishing into bats, dash swoop, wing flaps; also vanishing tricks of others (Doll's box, decoys) and dark wings. Played very low for big wings.  
*Sound:* A heavy velvet cape snapping and swirling. Cloth only.

**`squeak`** · 0.2 s · ensemble  
*Plays:* He sends out a bat; bat skills. Perk-like.  
*Sound:* Two tiny cheerful bat squeaks with a flutter.

**`bat`** · 0.25 s · ensemble  
*Plays:* Bats flying in and attacking (his boss form and bat minions).  
*Sound:* A quick leathery flutter and one high chitter.

**`batswarm`** · 0.7 s · ensemble  
*Plays:* Bat burst and Swarm Ultimate; the Count's entrance.  
*Sound:* Many wings bursting out at once, squeaks riding on top. Wide, swirling.

**`nip`** · 0.25 s · ensemble  
*Plays:* A bat bites and latches; drinking starts; small creatures nibbling.  
*Sound:* A tiny sharp bite with a little suck.

**`grasp`** · 0.35 s · ensemble  
*Plays:* He reaches out to drain blood.  
*Sound:* A slow, creeping reach: airy, tense, low.

**`snatch`** · 0.3 s · ensemble  
*Plays:* He catches a victim; a monkey snatches your goods; a hand seizes somebody.  
*Sound:* A sudden tight grab: "fwak!".

**`gulp`** · 0.25 s · ensemble  
*Plays:* Drinking blood, drinking the dealer's potion, something being swallowed.  
*Sound:* A comic cartoon "glug".

**`cryJracula`** · 0.9 s · ensemble · fixed pitch  
*Plays:* His Ultimate. Fixed pitch.  
*Sound:* An aristocratic, theatrical short laugh-cry, "ah-HAAA", smooth and dark.


## 13. Jacques (cursed captain: rapier and anchor)

**`rapier`** · 0.25 s · ensemble  
*Plays:* First three rapier blows.  
*Sound:* A very thin, whippy "fwit" with a faint wire ring. Higher and thinner than John's sword.

**`rapierBig`** · 0.35 s · ensemble  
*Plays:* The final lunge and the hook's stab.  
*Sound:* A longer, stronger thrust through air.

**`thrust`** · 0.3 s · effects  
*Plays:* Dash lunge (Jacques), spear angels, spider legs, an angel companion.  
*Sound:* A straight, fast forward "shhkt" of a point. No sideways swish.

**`anchorGrab`** · 0.35 s · ensemble  
*Plays:* He takes hold of the anchor or it comes back to his hand; scythes and shields caught by bosses. Perk cue.  
*Sound:* Iron ring into a gloved hand: heavy "chunk" with chain-and-rope creak.

**`anchorThrow`** · 0.5 s · ensemble  
*Plays:* Anchor thrown (ranged) and the Baron's shield throw.  
*Sound:* A hard heave, heavy iron whooshing out, rope paying out.

**`anchorLand`** · 0.6 s · ensemble  
*Plays:* Anchor crashing onto the ground.  
*Sound:* A huge low iron "KRUNG" into stone, short ring.

**`ropePull`** · 0.3 s · ensemble  
*Plays:* Rope hauled tight: anchor coming home, lasso reeling in, pulls by bandage or tongue. Perk cue.  
*Sound:* A tense creaking rope zipping through hands.

**`anchorSwing`** · 0.6 s · ensemble  
*Plays:* Anchor Swing Special: once round in front.  
*Sound:* A very slow, very deep circular "VWOOOM" with rope creak.

**`anchorWake`** · 1 s · ensemble  
*Plays:* Cursed Anchor Ultimate: the anchor rises by itself.  
*Sound:* Eerie iron groan and sea moan, swelling. Ghostly ship.

**`kraken`** · 1.4 s · ensemble  
*Plays:* The Kraken perk: tentacle arms grow from a Fighter's back (silent on Jacques himself).  
*Sound:* A wet, deep unfurling with a sea-monster moan.

**`lash`** · 0.3 s · ensemble  
*Plays:* A tentacle whipping out; the Brute and Horror striking.  
*Sound:* A wet whip: fast swing and soft slap at the end.

**`cryJacques`** · 0.9 s · ensemble · fixed pitch  
*Plays:* His Ultimate. Fixed pitch.  
*Sound:* An old sea dog's hoarse, long "ARRRR-HA!". Salt and gravel.


## 14. Jasper (mad scientist)

**`clip`** · 0.18 s · ensemble  
*Plays:* His three clipboard swings.  
*Sound:* A light flat board flicked through air with a paper flutter.

**`labThrow`** · 0.3 s · ensemble  
*Plays:* He throws lab equipment (and many flasks in his Ultimate).  
*Sound:* A quick underarm toss, a little glass-and-tin rattle.

**`fuse`** · 0.5 s · ensemble  
*Plays:* The explosive beaker is lit; a bloated corpse about to burst.  
*Sound:* A fizzing, sputtering fuse. Nervous.

**`shatter`** · 0.45 s · ensemble  
*Plays:* A flask or any glass or stone shell breaking. Perk cue.  
*Sound:* Bright glass smash with a few shards tinkling. Short.

**`gas`** · 0.5 s · ensemble  
*Plays:* A poison cloud puffing out (flask, doll, witch, acid). Perk cue.  
*Sound:* A soft hissing "pffsss" with bubbles.

**`cough`** · 0.4 s · ensemble  
*Plays:* Somebody poisoned coughing; a bad potion.  
*Sound:* A short comic cough. Neutral voice.

**`iceburst`** · 0.6 s · ensemble  
*Plays:* A freezing flask bursting.  
*Sound:* A crisp crack of sudden ice and crystal shimmer.

**`cryJasper`** · 0.7 s · ensemble · fixed pitch  
*Plays:* His Ultimate. Fixed pitch.  
*Sound:* A nervous genius's high excited "AH-haha!" No words.


## 15. Jackson (farmer: hoe, lasso, horse)

**`hoe`** · 0.3 s · ensemble  
*Plays:* Three of the four hoe blows.  
*Sound:* A wooden tool with an iron head swung: mid, woody whoosh.

**`hoeBig`** · 0.4 s · ensemble  
*Plays:* The fourth blow and his dash charge.  
*Sound:* A wider, harder heave of the hoe.

**`snap`** · 0.25 s · ensemble  
*Plays:* Lasso lashes 1 and 2.  
*Sound:* A rope whipping and a dry crack at the end. Light.

**`snapBig`** · 0.35 s · ensemble  
*Plays:* Last lash, loop thrown, roots or doll arms snapping.  
*Sound:* A loud, fat whip crack.

**`ropeWhirl`** · 0.3 s · ensemble  
*Plays:* The lasso spinning overhead before lashing or catching.  
*Sound:* Two soft circular "whup whup" of rope.

**`whistle`** · 0.7 s · ensemble · fixed pitch  
*Plays:* He whistles for his horse (Ultimate). Fixed pitch.  
*Sound:* A farmer's loud two-part whistle. Different tune from `wolfCommand`.

**`neigh`** · 0.8 s · ensemble · fixed pitch  
*Plays:* The horse arrives and rears. Fixed pitch (played lower in his other look).  
*Sound:* A friendly, spirited horse whinny.

**`hoof`** · 0.2 s · ensemble  
*Plays:* Every hoof beat while riding, the walk on the map, beast charges.  
*Sound:* One pair of hoof knocks on a road "clip-clop", quiet.

**`poof`** · 0.3 s · ensemble  
*Plays:* The horse appears or leaves.  
*Sound:* A soft straw-and-dust "pff".

**`cryJackson`** · 0.8 s · ensemble · fixed pitch  
*Plays:* His Ultimate. Fixed pitch.  
*Sound:* A hearty "YEE-HAA"-like holler without words.


## 16. Jupiter (god of lightning)

**`volt`** · 0.4 s · ensemble  
*Plays:* Thunder fists blows 1 and 2; electric dash.  
*Sound:* A fast punch whoosh wrapped in crackling static.

**`voltBig`** · 0.4 s · ensemble  
*Plays:* The third, paralysing blow.  
*Sound:* Bigger, with a harder snap of current.

**`voltHit`** · 0.4 s · ensemble  
*Plays:* His fists hitting; Tesla Zombie's shock; anyone being numbed.  
*Sound:* A punch thud with a short electric "bzzt".

**`electricDash`** · 0.4 s · ensemble  
*Plays:* His dash; other electric dashes and the EMP.  
*Sound:* A lightning-quick "zzZIP" past you.

**`joltcast`** · 0.4 s · ensemble  
*Plays:* Lightning bolt fired.  
*Sound:* A sharp charged crack leaving the hand.

**`joltHit`** · 0.4 s · ensemble  
*Plays:* Lightning bolt or storm striking somebody.  
*Sound:* A loud bright zap with a thud: "KZAK".

**`boltcharge`** · 0.6 s · ensemble  
*Plays:* Lightning building up: before Thunderstrike and beam, a Tesla charging, the Fallen Deity aiming.  
*Sound:* A rising electric hum and crackle that swells to a peak. No bang.

**`joltstrike`** · 0.6 s · ensemble  
*Plays:* Thunderstrike and the Wrath of Heaven strikes.  
*Sound:* A lightning bolt right next to you: crack and short thunder tail. Smaller than `thunder`.

**`joltbeam`** · 0.5 s · ensemble  
*Plays:* Lightning beam.  
*Sound:* A solid roaring electric stream, starting with a snap.

**`thunder`** · 1.3 s · ensemble  
*Plays:* Jupiter's Ultimate starts; boss entrances; lightning over the title screen.  
*Sound:* Real rolling thunder: sharp crack then deep rumble.

**`strike`** · 0.5 s · ensemble  
*Plays:* A lightning bolt from the sky (the Deity's smite, the laboratory entrance).  
*Sound:* A violent close strike, drier and shorter than `thunder`.

**`zap`** · 0.4 s · ensemble  
*Plays:* Electric sparks: chain lightning, floor discharge, perks. Perk cue.  
*Sound:* A short lively "bzzAP".

**`cryJupiter`** · 0.9 s · ensemble · fixed pitch  
*Plays:* His Ultimate. Fixed pitch.  
*Sound:* A mighty, deep, commanding god's shout with a wide echo, "HOOOAH!".


## 17. Boss voices (spoken lines in speech bubbles)

Each plays once when the bubble appears at the boss's entrance. **No words**: wordless syllables with the rhythm and feeling of the written line, about as long as the bubble. All fixed pitch. Each voice must be recognisably a different creature.

**`sayHulk`** · 2 s · effects · fixed pitch  
*Plays:* The Grave Giant: "BRAINS!!!!"  
*Sound:* A huge, rotten, wet bellow: one drawn-out two-beat roar. Dumb and enormous.

**`sayPharaoh`** · 2.8 s · ensemble · fixed pitch  
*Plays:* The Cursed Pharaoh: "YOU WILL BE A WORTHY SACRIFICE!"  
*Sound:* Proud, measured, dry royal voice doubled by a hollow tomb echo and a little sand hiss.

**`sayOldman`** · 1.8 s · ensemble · fixed pitch  
*Plays:* The Alpha Wolf still as a harmless old man: "YOU SHOULDN'T HAVE COME HERE!"  
*Sound:* Thin, quavering old man that cracks into a growl at the end.

**`sayCount`** · 2.4 s · ensemble · fixed pitch  
*Plays:* The Count: "YOUR BLOOD SMELLS SWEET."  
*Sound:* Slow, silky, aristocratic low voice with a soft breath tail. Seductive, cold.

**`sayDreamer`** · 2.9 s · ensemble · fixed pitch  
*Plays:* The Drowned Dreamer (the bubble shows strange runes).  
*Sound:* Several mouths under water, not quite together, with bubbles and a deep drone. Alien; no human feeling.

**`sayFrank`** · 3.2 s · ensemble · fixed pitch  
*Plays:* The Professor's Monster: "WHY AM I ALIVE?"  
*Sound:* Slow, heavy, broken, sorrowful groaning question, rising at the end then sinking.

**`sayShin`** · 3 s · ensemble · fixed pitch  
*Plays:* The Shinigami: "OMAE WA MOU SHINDEIRU!" (written only; do not say the words and do not imitate any anime)  
*Sound:* Dry, cold, very low ritual voice with a whisper an octave above. Still and final.

**`sayJack`** · 3 s · ensemble · fixed pitch  
*Plays:* Jack the Reaper: "IT'S TIME FOR THE HARVEST!"  
*Sound:* A crooked, gleeful, husky scarecrow voice ending in a short dry chuckle.

**`sayReaper`** · 3 s · ensemble · fixed pitch  
*Plays:* Death (road boss): "I HAVE BEEN LOOKING FOR YOU…"  
*Sound:* Very slow deep whisper-voice from an empty hood, long cold echo.

**`sayDrake`** · 2.7 s · ensemble · fixed pitch  
*Plays:* The Infernal Drake: "YOU HAVE MET YOUR DOOM!"  
*Sound:* Gigantic dragon growl shaped like speech, with furnace rumble and crackle.

**`sayGod`** · 3 s · ensemble · fixed pitch  
*Plays:* The Fallen Deity: "I'VE HAD ENOUGH OF YOU, HEATHEN!"  
*Sound:* Furious, thunderous, many-voiced god, with a rumble of storm.

**`sayMurderer`** · 3.4 s · ensemble · fixed pitch  
*Plays:* The Masked Murderer (road boss): "YOU WILL BE A FINE ADDITION TO MY COLLECTION!"  
*Sound:* Muffled behind a mask, quiet, calm, breathy. Creepier for not shouting.

**`sayWitch`** · 4.5 s · ensemble · fixed pitch  
*Plays:* The Swamp Witch: "DOUBLE, DOUBLE, TOIL AND TROUBLE…" in a sing-song rhyme.  
*Sound:* High cracked sing-song in a clear four-line rhythm, gleeful.

**`sayBaron`** · 3.4 s · ensemble · fixed pitch  
*Plays:* The Betrayed Baron: "ARE YOU HERE TO END MY TORTURE?"  
*Sound:* A tired, noble, ghostly man's voice, sighing, long castle reverb.

**`sayTux`** · 1.8 s · ensemble · fixed pitch  
*Plays:* The carnival showman, frightened, before the Doll takes him: "It's not me I swear!"  
*Sound:* A panicky man's rapid high babble, voice breaking.

**`sayWoman`** · 1.2 s · ensemble · fixed pitch  
*Plays:* A woman on the road calling "Help!" before the Masked Murderer.  
*Sound:* One short, frightened, wordless cry "aah-EH!". Clear but not gruesome.

**`sayTeacher`** · 1 s · ensemble · fixed pitch  
*Plays:* The old swordsman instructor praising or talking in the tutorial.  
*Sound:* A warm, gruff old man's short "hm-hm, hah" mumble. Kind.

**`sayPilgrim`** · 3.2 s · ensemble · fixed pitch  
*Plays:* The stranger on the road, and the dying angel: "I cannot offer much…" / "Please… take this…"  
*Sound:* A soft, gentle, weary murmur, hopeful.

**`sayDealer`** · 3.6 s · ensemble · fixed pitch  
*Plays:* The potion seller on the road: "This potion will give you extraordinary health…"  
*Sound:* A slippery, over-friendly salesman lilt, a little too high.


## 18. Boss entrances and boss moments

**`boss`** · 1.5 s · effects · fixed pitch  
*Plays:* A boss's name appears across the screen; also when a boss enters its second, raging half. Fixed pitch.  
*Sound:* An ominous deep brass-and-drum "DUN… DUN" with low rumble. Danger, not victory.

**`bossdie`** · 1.5 s · effects  
*Plays:* A boss is defeated, slow motion and flash.  
*Sound:* A grand collapse: a long falling groan-boom with several thuds, then relief.

**`falling`** · 1.2 s · effects  
*Plays:* Something huge falling from the sky (the Giant's coffin, the Count's coffin, Drake, Gargoyle). Swells.  
*Sound:* A descending whistle of wind growing into a roar. No impact.

**`slam`** · 0.5 s · effects  
*Plays:* Any big crash onto the ground: bosses landing, lava slam, heavy stomps. Very common with bosses.  
*Sound:* A massive "THOOM" with debris. Deep, short.

**`graveSlam`** · 0.9 s · ensemble  
*Plays:* The Grave Giant's coffin crashing down in the entrance.  
*Sound:* A giant wooden coffin smashing into earth: boom, wood crack, soil and stones.

**`quake`** · 1.5 s · effects  
*Plays:* The ground breaks or shakes (breaking street, beam charge-up, heavy slam, turning to stone).  
*Sound:* A long deep ground rumble with cracking rock.

**`boom`** · 0.6 s · effects  
*Plays:* Explosions (grenade-like barrels, pumpkin bombs, entrances).  
*Sound:* A round cartoon explosion: hit, low body, short debris.

**`blast`** · 0.5 s · ensemble  
*Plays:* Jane's grenade, Jasper's explosive flask and beaker, bursting corpses.  
*Sound:* A tighter, sharper, brighter explosion than `boom`.

**`giant`** · 0.6 s · effects  
*Plays:* A giant's enormous swing (Grave Giant, Monster, Deity).  
*Sound:* A very low, slow "WHOOOM" of a huge limb. Swells.

**`roar`** · 1.2 s · effects  
*Plays:* Big monsters roaring (wolves, drake, gargoyle, monster, Deity and road beasts).  
*Sound:* A full beast roar: rough, low, long. No melody.

**`growl`** · 0.9 s · ensemble  
*Plays:* Beasts warning (werewolf transform, Beast, Lurker).  
*Sound:* A low, tense, closed-mouth growl, swelling.

**`drake`** · 1.8 s · ensemble  
*Plays:* The Infernal Drake's great roar and its dive.  
*Sound:* A colossal dragon roar with fire rumble. The biggest creature voice.

**`scream`** · 0.9 s · ensemble  
*Plays:* A human scream: the old man turning into a wolf; victims in entrances.  
*Sound:* A terrified wordless scream, cartoon horror film, not distressing.

**`bones`** · 0.4 s · effects  
*Plays:* Bones cracking (werewolf transformation, giant bone landing, doll's head turning).  
*Sound:* A quick series of knuckly cracks.

**`heart`** · 0.5 s · ensemble  
*Plays:* Heartbeat in tense entrances; Jerome healing by a marked kill.  
*Sound:* One deep "lub-dub". Soft, round.

**`tear`** · 0.6 s · ensemble  
*Plays:* Something ripping open (wolf skin, Jack bursting up).  
*Sound:* A big fabric-and-flesh rip with rushing air, comic not gory.

**`sunCharge`** · 0.6 s · ensemble  
*Plays:* The Pharaoh or a laser gathering light. Swells.  
*Sound:* A rising shimmering hot hum.

**`sunbeam`** · 1.2 s · ensemble  
*Plays:* Beam of sunlight striking down.  
*Sound:* A searing golden blast with sizzle and wide ring.

**`pillar`** · 1 s · ensemble  
*Plays:* A fire pillar bursting from the ground.  
*Sound:* A deep roaring upward jet of fire.

**`summon`** · 1.1 s · effects  
*Plays:* A boss calls helpers. Fixed feel. Perk cue for helper perks.  
*Sound:* A dark swirling conjuring swell ending in a low thud.

**`raise`** · 0.7 s · ensemble  
*Plays:* The dead rise again as your ghost helper; a revival reward.  
*Sound:* A spooky upward sigh with rattling earth and faint choir.

**`suck`** · 0.4 s · ensemble  
*Plays:* A monster leaps to bite and drinks (vampire, leech, priest's drain).  
*Sound:* A wet reversed-air slurp. Comic.

**`hurl`** · 0.3 s · ensemble  
*Plays:* The Fallen Deity throws a thunderbolt.  
*Sound:* A mighty heave with crackle.

**`firebeam`** · 1.1 s · ensemble  
*Plays:* The Drake's or a laser's great beam starts burning.  
*Sound:* A huge roaring beam of fire, strong onset.

**`firehum`** · 0.5 s · ensemble  
*Plays:* Repeats every 0.4 s while the beam burns.  
*Sound:* A seamless low roaring fire hum, no attack, so repeats blend.

**`laser`** · 0.6 s · ensemble  
*Plays:* Not played at the moment (kept for a beam attack).  
*Sound:* A smooth buzzing magic beam. Lowest priority.

**`rain`** · 1.5 s · ensemble  
*Plays:* The Drowned Dreamer's black rain starts.  
*Sound:* A sudden heavy downpour with a distant drone.

**`laugh`** · 0.9 s · ensemble  
*Plays:* The Count puts out the light (Darkness).  
*Sound:* A deep echoing wordless villain laugh, descending.

**`cackle`** · 1 s · ensemble  
*Plays:* Jack the Reaper, imps and the butler laughing.  
*Sound:* A high, crackly, short cackle. Mischievous.

**`reaperCall`** · 0.8 s · ensemble  
*Plays:* Death or the Shinigami calling their scythe or swords. Used high and low.  
*Sound:* A cold hollow rising whistle-moan.

**`rasp`** · 0.6 s · ensemble  
*Plays:* Death's rasping breath; portal and whirl attacks.  
*Sound:* A long dry dead inhale-exhale.

**`scythe`** · 0.35 s · ensemble  
*Plays:* The scythe swung or thrown; whirl, cleaver and reap attacks.  
*Sound:* A long, wide, singing blade sweep, lower than a sword.

**`scytheWhirl`** · 0.55 s · ensemble  
*Plays:* Repeats while a scythe, cleaver or whirl spins.  
*Sound:* One rotation of a heavy blade "whum-shh", seamless when repeated, quiet.

**`goldblade`** · 0.4 s · ensemble  
*Plays:* The Baron's golden wave: sword raised and released.  
*Sound:* A gleaming metallic surge with a bright ring.

**`goldcut`** · 0.4 s · ensemble  
*Plays:* Not played at the moment.  
*Sound:* A golden, ringing version of `cut`. Lowest priority.

**`shieldBounce`** · 0.4 s · ensemble  
*Plays:* The Baron's shield thrown, bouncing and striking.  
*Sound:* A round shield "BWONG" off stone, short ring. Same object every bounce.

**`clank`** · 0.4 s · ensemble  
*Plays:* Armour and iron pots: Possessed Armour, the Baron's bash, a guard of a Frighter, the witch's cauldron.  
*Sound:* A heavy hollow iron clang.

**`creak`** · 0.5 s · ensemble  
*Plays:* Old wood bending: stumps and roots, doll, jack in the box, spider and hand creeping. Played low and high.  
*Sound:* A slow wooden/leather creak. Must work sped up. Takes should be about half a second, not a click.

**`skitter`** · 0.4 s · ensemble  
*Plays:* Spiders, scarabs and the crawling hand running.  
*Sound:* Many tiny dry legs tapping fast.

**`wingbeat`** · 0.25 s · ensemble  
*Plays:* Wings of flying Frighters (very quiet), a moth's dust, Jracula's flap.  
*Sound:* One soft leathery/feathery "fwuff".

**`swoop`** · 0.3 s · ensemble  
*Plays:* A flying thing diving; broom, ghost and crow passes.  
*Sound:* A rushing downward-then-up pass of air.

**`dive`** · 0.3 s · ensemble  
*Plays:* The Shinigami's rushing cuts and the witch's broom.  
*Sound:* A fast hard rush of air with an edge. Tighter than `swoop`.

**`dreamer`** · 0.4 s · ensemble  
*Plays:* The Drowned Dreamer's gaze darkening your mind.  
*Sound:* A low underwater throb with a warped whisper.

**`lob`** · 0.3 s · effects  
*Plays:* Anything thrown in a high arc: rocks, bones, crockery, pumpkins, flasks, hat.  
*Sound:* A lazy tumbling "hwup-whoo".

**`witchlaugh`** · 1 s · ensemble · fixed pitch  
*Plays:* The witch cackling, often. Fixed pitch.  
*Sound:* The classic witch cackle, own melody, rising then rattling down.

**`acid`** · 0.25 s · ensemble  
*Plays:* The witch pours acid; the puddle sizzles (repeats).  
*Sound:* A bubbling sizzle.

**`hexed`** · 0.6 s · ensemble  
*Plays:* A hex: somebody turns into a frog or back.  
*Sound:* A wobbly magic "bweeoop" with sparkles. Funny.

**`ribbit`** · 0.35 s · ensemble  
*Plays:* Frogs and toads.  
*Sound:* A fat cartoon croak.

**`ghost`** · 0.35 s · ensemble  
*Plays:* A ghost swooping at you.  
*Sound:* A short airy "woooh" with a shiver.

**`ghostBlade`** · 0.35 s · ensemble  
*Plays:* A Spectral Soldier's sword.  
*Sound:* A sword swish from far away: hollow, reversed-sounding.

**`wail`** · 0.8 s · ensemble  
*Plays:* Ghostly Frighters crying (ghost, onryo, choir, angels, lantern, priest).  
*Sound:* A thin mournful wordless wail.

**`woodSwing`** · 0.3 s · ensemble  
*Plays:* The Possessed Doll's wooden fist.  
*Sound:* A stiff wooden arm swinging, with a joint creak.

**`clack`** · 0.1 s · ensemble  
*Plays:* Wooden doll parts knocking: steps, jaw, arms returning.  
*Sound:* One dry wooden "klak".

**`dolllaugh`** · 1.2 s · ensemble · fixed pitch  
*Plays:* The Possessed Doll laughing. Fixed pitch.  
*Sound:* A slow wind-up-toy child-puppet laugh with ticking clockwork. Creepy, not a real child.

**`clownlaugh`** · 0.9 s · ensemble  
*Plays:* Creepy Clown.  
*Sound:* A honking, wobbly clown giggle.

**`clownmad`** · 0.9 s · ensemble  
*Plays:* The clown going mad, jack in the box, giant puppet.  
*Sound:* A manic, cracking, rising laugh.

**`giggle`** · 0.8 s · ensemble  
*Plays:* Monkeys, jester and the helper monkey.  
*Sound:* A cheeky chattering giggle.

**`jingle`** · 0.35 s · ensemble  
*Plays:* Jester's bells as it throws knives.  
*Sound:* A few small jester bells.

**`boing`** · 0.6 s · ensemble  
*Plays:* Jack in the Box springing open.  
*Sound:* A rubbery metal spring "BOI-OING". Cartoon.

**`boxhop`** · 0.3 s · ensemble  
*Plays:* The box hopping along.  
*Sound:* A hollow wooden box bumping down.


## 19. Frighter minions: their blows

**`fist`** · 0.25 s · effects  
*Plays:* Zombie, thrall, bloated corpse swipes; the Monster's and Doll's thumps; footfalls of crawling giants.  
*Sound:* A slow, heavy arm swinging with a little rotten effort. Air only.

**`wrap`** · 0.2 s · ensemble  
*Plays:* Mummy, farmer and stump swipes.  
*Sound:* A swish of loose cloth strips and straw.

**`rusty`** · 0.3 s · ensemble  
*Plays:* Skeleton's and pirate's rusty blades.  
*Sound:* A scrappy, dull, rattly blade swish. No clean ring (that is John's).

**`slash`** · 0.3 s · effects  
*Plays:* Scarecrow Stalker's claw, fallen angels' swords, angel companions.  
*Sound:* A plain blade cut through air, neutral; darker than `bladeAir`.

**`slashBig`** · 0.35 s · effects  
*Plays:* Very large blades: Baron, Jack, dashing claws, air spikes that drive someone down.  
*Sound:* A big heavy sweep with a sharp edge.

**`katana`** · 0.3 s · ensemble  
*Plays:* The Shinigami's twin blades.  
*Sound:* Two very clean, thin, fast cuts with a pure ring.

**`tentacle`** · 0.3 s · ensemble  
*Plays:* Mutant and Drowned Dreamer arms.  
*Sound:* A thick wet limb swinging: "swlup".

**`wetClaw`** · 0.25 s · ensemble  
*Plays:* Swamp Lurkers.  
*Sound:* A dripping claw swipe.

**`coldClaw`** · 0.5 s · ensemble  
*Plays:* Crawling Child, Onryo, Lantern Ghost nails.  
*Sound:* Thin icy scratching swish with a shiver tail.

**`bite`** · 0.25 s · ensemble  
*Plays:* Magma Crawler, toad, jack in the box snapping.  
*Sound:* A quick jaw snap with a breath of growl.

**`bark`** · 0.3 s · ensemble  
*Plays:* Hellhound; wolf and dog perks. Perk cue.  
*Sound:* Two short rough barks. A monster hound, not a pet.

**`bow`** · 0.35 s · ensemble  
*Plays:* Skeleton and Fallen Archer shooting.  
*Sound:* Creak of the bow and a deep "twung".

**`pistol`** · 0.4 s · ensemble  
*Plays:* Pirate Gunner's shot.  
*Sound:* An old black-powder pistol: fat "POFF-bang", smokier than Jane's rifle.

**`flintlock`** · 0.4 s · ensemble  
*Plays:* He cocks and reloads.  
*Sound:* Two small mechanical clicks and a rammer scrape.

**`spit`** · 0.3 s · ensemble  
*Plays:* Web and abyss shots, ink archers.  
*Sound:* A juicy "ptoo".

**`soul`** · 0.4 s · ensemble  
*Plays:* Cursed lights and orbs cast; demon perks. Perk cue.  
*Sound:* A soft eerie "whooom-ooh" of dark magic.

**`squelch`** · 0.25 s · ensemble  
*Plays:* Wet landings and blobs: slimes hopping, frog tongue, ink splats, the swamp.  
*Sound:* A comic "splurt".

**`whip`** · 0.3 s · ensemble  
*Plays:* A mummy's bandage shooting out.  
*Sound:* A fast cloth strip whipping and going taut.

**`shriek`** · 0.8 s · ensemble  
*Plays:* Flying Horror, moth, gargoyle and broods screeching.  
*Sound:* A short shrill monster screech, not painful.


## 20. Frighter minions: their voices (when they attack or die)

Only one of these plays at a time, about once a second at most. Short, wordless, low in the mix, with character. Big variants play slowed down.

**`groan`** · 0.9 s · effects  
*Plays:* Zombies (also bosses, lower).  
*Sound:* The classic lazy "uuhhrr" of the dead. Gurgly, dim.

**`moan`** · 0.5 s · ensemble  
*Plays:* Bandage mummy and Pharaohs.  
*Sound:* A dry, dusty, hollow moan through bandages.

**`mummyCall`** · 0.6 s · ensemble  
*Plays:* Mummy.  
*Sound:* A muffled, rising "mmMRRH". Shorter and more closed than `moan`.

**`rattle`** · 0.4 s · ensemble  
*Plays:* Skeletons.  
*Sound:* Teeth and ribs chattering.

**`snarl`** · 0.5 s · ensemble  
*Plays:* Werewolves; dash-pounce start.  
*Sound:* A fast vicious snarl.

**`hiss`** · 0.6 s · ensemble  
*Plays:* Vampires, spiders, magma, Jorogumo.  
*Sound:* A sharp breathy hiss with teeth.

**`choke`** · 0.35 s · ensemble  
*Plays:* Thralls, stalker, crawling child, farmer.  
*Sound:* A strangled "kh-ghh".

**`gurgle`** · 0.35 s · ensemble  
*Plays:* Slimes, leeches, mutant, corpses, octopus.  
*Sound:* A bubbling throat glug.

**`caw`** · 0.3 s · ensemble  
*Plays:* Carrion Crow before diving.  
*Sound:* A harsh double crow caw.

**`avast`** · 0.5 s · ensemble  
*Plays:* Drowned Pirates and Pirate Gunners.  
*Sound:* A waterlogged, hoarse wordless "aaarr". Weaker and wetter than Jacques's `cryJacques`.


## 21. Enemy spells, helpers and relics

**`shroud`** · 0.35 s · ensemble  
*Plays:* A Fighter with the shroud perk brushing past a Frighter.  
*Sound:* A soft dark whisper of smoke.

**`spirit`** · 1 s · ensemble  
*Plays:* A relic calls a fighting spirit. Perk-like.  
*Sound:* A bright airy ghostly rush with a friendly chime.

**`spiritGuard`** · 1 s · ensemble  
*Plays:* A spirit blocks a blow for you.  
*Sound:* A protective glassy "DOOM-shimmer".

**`soulcall`** · 0.35 s · ensemble  
*Plays:* Death Touch; dolls' flying arms.  
*Sound:* A quick ghostly indrawn voice.

**`bellToll`** · 1.5 s · ensemble · fixed pitch  
*Plays:* The Grave Bell perk tolls. Perk cue. Fixed pitch.  
*Sound:* One deep church bell, dark, with natural tail.

**`stoneHum`** · 0.6 s · ensemble  
*Plays:* Turning to stone or a standing stone waking.  
*Sound:* A grinding, humming stone resonance, swelling.

**`stoneBurst`** · 0.5 s · ensemble  
*Plays:* Stone shell bursting. Perk cue.  
*Sound:* A sharp crack and chunks flying.


## 22. Game flow, menus, map and rewards

**`click`** · 0.08 s · ensemble  
*Plays:* Any menu button that has no sound of its own.  
*Sound:* A soft, short wooden click. Quiet, never tiring.

**`pick`** · 0.1 s · ensemble · fixed pitch  
*Plays:* Choosing a Fighter, reward, or map spot. Fixed pitch.  
*Sound:* A firmer, brighter confirming "tok-ting".

**`reward`** · 0.7 s · ensemble · fixed pitch  
*Plays:* The reward screen opens, code accepted, tutorial praise. Fixed pitch.  
*Sound:* A happy little rising flourish of music box and bells.

**`ready`** · 0.4 s · ensemble · fixed pitch  
*Plays:* The energy bar is full / a special thing is ready. Fixed pitch.  
*Sound:* A clear, short double chime "ding-DING". Must cut through a fight without annoying.

**`pickup`** · 0.3 s · ensemble · fixed pitch  
*Plays:* Ammo or energy picked up. Fixed pitch.  
*Sound:* A quick bright "blip-clink", leather pouch and coin. Not a famous game coin.

**`heal`** · 0.5 s · ensemble · fixed pitch  
*Plays:* A heart is picked up or health restored. Fixed pitch. Perk cue.  
*Sound:* A warm soft rising glow with a gentle chime.

**`stage`** · 0.7 s · ensemble · fixed pitch  
*Plays:* A stage begins (title card). Fixed pitch.  
*Sound:* A low brooding drum-and-bell sting.

**`wave`** · 0.6 s · ensemble · fixed pitch  
*Plays:* A new wave; a Versus round is announced. Fixed pitch.  
*Sound:* A short alert horn-drum. Smaller than `boss`.

**`win`** · 1.4 s · ensemble · fixed pitch  
*Plays:* Stage cleared, campaign won, Versus round won, unlock. Fixed pitch.  
*Sound:* A short triumphant spooky-cheerful fanfare (own melody).

**`over`** · 1 s · ensemble · fixed pitch  
*Plays:* The Fighter dies / defeat. Fixed pitch (also played higher).  
*Sound:* A short sad falling phrase, music box winding down.

**`gong`** · 1.5 s · ensemble · fixed pitch  
*Plays:* Versus "Fight!" and time up. Fixed pitch.  
*Sound:* A boxing-arena meets temple gong strike.

**`tick`** · 0.08 s · ensemble  
*Plays:* Versus clock's last seconds; a Tesla device charging.  
*Sound:* A dry clock tick.

**`ko`** · 0.6 s · ensemble  
*Plays:* Versus knock-out.  
*Sound:* A huge final impact with a deep echoing boom. Bigger than any normal hit.


---
Checked by script against the game: 327 sound effects, all described once.
