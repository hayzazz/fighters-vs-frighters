# Handover for Codex: make every sound effect like it was before

Before you added sound files, **Fighters vs Frighters** made every effect with code while it ran. The owner wants the sound files to sound like **those original effects**. This document lists every non-music sound: its name, when it plays, and exactly what the original was made of. **Leave all music alone.** It replaces `SOUND_HANDOVER.md`.

The owner is not a programmer: talk in short, plain sentences about what they will hear. Do one group at a time and let them listen.

## Where the originals are

- They still run: open `extras/Sound-Preview.html` and press **Old**. That is the reference. Your ears and imagination are not; do not "improve" a sound.
- The recipes are the list `SFX` in `js/audio.js`, with the helpers `tone`, `noise`, `voice`, `crackle`, `rumble`, `ring` above it. Each entry below repeats its recipe, in words and as code. **If words and code differ, the code wins.**
- The surest way to match them is not to imitate them by hand: run those same functions in a browser with an `OfflineAudioContext`, once per take, with the effect's level (the `LEVEL` table) applied, and save the result as the WAV. Include the echo (`send`) tail. Random numbers must come from the audio code's own `MR`, so takes differ slightly, as before.

## Reading the recipes

- "at 0.05 s" is when a layer starts. "strong / medium / soft / faint" is how loud a layer is compared with the others.
- "level ×2" is how much the whole effect is turned up in the game.
- "fixed pitch": the game never varies it. Others are varied 0.93 to 1.07× and also played lower or higher for big or small Frighters.

## How the game plays them (this changes how you must record)

- **Layers.** One hit is usually three sounds at once: the **swing** (weapon through air), the **impact** (what the weapon does when it lands) and the **material** (`on...`, what the Frighter is made of). The last swing or blow of a combo adds `heft` or `heavyHit`. So: a swing contains **no** impact, an impact contains **no** swing and little of the victim, a material sound is soft and short and contains **no** weapon.
- **Pitch.** The game plays one file at other speeds: lower for big or boss Frighters (down to about 0.5×), higher for small ones (up to 2×), and 0.93–1.07× at random every time. Record at the normal pitch and make sure the file still works slowed down and sped up. Entries marked **fixed pitch** get no random change.
- **Loudness is inside your file.** The game does not balance recordings for you. Keep one consistent level per kind: every take must measure RMS between −25 and −12 dBFS over the whole clip with peaks below 0 dBFS (aim around −3). Keep the balance between sounds that the originals had (including their level).
- **Repeats.** The same name within 45 ms is played once, and at most about 14 sounds run at once. Two takes per sound (three for the very frequent ones is welcome); the game never plays the same take twice in a row. The takes must be clearly siblings: same sound, small differences.
- **Reuse.** One name often serves several characters, at different speeds. 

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

1. Material layers, impacts and John.
2. The other eleven Fighters.
3. Bosses.
4. Frighter minions, the road, menus and rewards.


## 1. Material layers: what a blow lands on

**`onFlesh`** · effects  
*Plays:* A hit on any ordinary Frighter (zombies, wolves, vampires, demons, angels) and on the other player in Versus. The most heard sound in the game.  
*Original sound:* 0.1 s, level ×2.1  
- at 0 s: muffled noise (below) 620 Hz sweeping down to 170, 0.07 s long, strong
- at 0 s: pure tone 96 Hz sliding down to 52, 0.1 s long, medium

```js
onFlesh: () => { noise(.07, { f: 620, slide: 170, vol: .5 }); tone(96, .1, { slide: -44, vol: .34 }); }
```

**`onBone`** · ensemble  
*Plays:* A hit on a Skeleton Warrior, Skeleton Archer or Death.  
*Original sound:* 0.12 s, level ×1.9  
- at 0 s: narrow whistling air (around) 1840 Hz, 0.02 s long, strong
- at 0 s: soft hollow tone 506 Hz sliding down to 346, 0.04 s long, medium
- at 0.04 s: narrow whistling air (around) 2303 Hz, 0.02 s long, medium
- at 0.04 s: soft hollow tone 470 Hz sliding down to 310, 0.04 s long, soft
- at 0.08 s: narrow whistling air (around) 1532 Hz, 0.02 s long, medium
- at 0.08 s: soft hollow tone 452 Hz sliding down to 292, 0.04 s long, soft

```js
onBone: () => { [0, .035, .08].forEach((d, i) => { noise(.022, { t: at(d), type: 'bandpass', f: rnd(1500, 2700), q: 3.5, vol: .5 - i * .12 }); tone(rnd(420, 760), .035, { t: at(d), type: 'triangle', slide: -160, vol: .26 - i * .06 }); }); }
```

**`onMetal`** · ensemble  
*Plays:* A hit on Possessed Armour, the Baron or the Tesla Zombie.  
*Original sound:* 0.42 s, level ×1.7  
- at 0 s: 4 soft hollow tones together at 523 Hz, 1187 Hz, 1864 Hz, 2790 Hz, longest 0.42 s, faint, with a little echo
- at 0 s: thin hiss (above) 3000 Hz, 0.03 s long, medium

```js
onMetal: () => { ring([523, 1187, 1864, 2790], .42, .09, { type: 'triangle', send: .1 }); noise(.025, { type: 'highpass', f: 3000, vol: .34 }); }
```

**`onStone`** · ensemble  
*Plays:* A hit on the Gargoyle, Magma Crawler or Barnacle Brute.  
*Original sound:* 0.17 s, level ×2.5  
- at 0 s: band of air noise (around) 1050 Hz, 0.06 s long, strong
- at 0 s: soft hollow tone 148 Hz sliding down to 88, 0.09 s long, medium
- at 0.06 s: narrow whistling air (around) 2349 Hz, 0.02 s long, soft
- at 0.1 s: narrow whistling air (around) 2341 Hz, 0.02 s long, soft
- at 0.15 s: narrow whistling air (around) 1606 Hz, 0.02 s long, soft

```js
onStone: () => { noise(.06, { type: 'bandpass', f: 1050, q: 1.6, vol: .5 }); tone(148, .09, { type: 'triangle', slide: -60, vol: .36 }); [.06, .1, .15].forEach(d => noise(.022, { t: at(d), type: 'bandpass', f: rnd(1500, 3200), q: 3, vol: .16 })); }
```

**`onWood`** · ensemble  
*Plays:* A hit on the Possessed Doll, Jack in the Box or Living Stump.  
*Original sound:* 0.07 s, level ×2.4  
- at 0 s: soft hollow tone 330 Hz sliding down to 210, 0.07 s long, strong
- at 0 s: soft hollow tone 505 Hz sliding down to 355, 0.04 s long, medium
- at 0 s: band of air noise (around) 1150 Hz, 0.03 s long, strong

```js
onWood: () => { tone(330, .07, { type: 'triangle', slide: -120, vol: .42 }); tone(505, .045, { type: 'triangle', slide: -150, vol: .24 }); noise(.03, { type: 'bandpass', f: 1150, q: 2.4, vol: .44 }); }
```

**`onSlime`** · ensemble  
*Plays:* A hit on slimes, the Mutant, Flying Horror, Flying Octopus, Drowned Dreamer, toad and swamp Lurkers.  
*Original sound:* 0.13 s, level ×1.9  
- at 0 s: muffled noise (below) 1000 Hz sweeping down to 190, 0.13 s long, medium
- at 0 s: pure tone 130 Hz sliding up to 280, 0.13 s long, medium
- at 0.08 s: muffled noise (below) 1500 Hz sweeping down to 500, 0.05 s long, soft

```js
onSlime: () => { noise(.13, { f: 1000, slide: 190, q: 6, vol: .36 }); tone(130, .13, { slide: 150, vol: .24 }); noise(.05, { t: at(.08), f: 1500, slide: 500, q: 7, vol: .2 }); }
```

**`onCloth`** · ensemble  
*Plays:* A hit on mummies, Pharaohs, the Scarecrow Stalker, Haunted Farmer and Jack the Reaper. Also when the ball of the road hits somebody.  
*Original sound:* 0.19 s, level ×2.1  
- at 0 s: band of air noise (around) 760 Hz sweeping down to 300, 0.1 s long, strong
- at 0.03 s: thin hiss (above) 3600 Hz, 0.16 s long, faint, swells in over 0.03 s

```js
onCloth: () => { noise(.1, { type: 'bandpass', f: 760, slide: 300, q: .8, vol: .46 }); noise(.16, { t: at(.03), type: 'highpass', f: 3600, vol: .08, attack: .03 }); }
```

**`onGhost`** · ensemble  
*Plays:* A hit on ghosts, spectres, Onryo, Crawling Child, Lantern Ghost and choirboys.  
*Original sound:* 0.24 s, level ×2.1  
- at 0 s: narrow whistling air (around) 1500 Hz sweeping down to 520, 0.2 s long, medium, with a little echo
- at 0 s: pure tone 430 Hz sliding down to 240, 0.24 s long, soft, wobbling 9 times a second, with echo

```js
onGhost: () => { noise(.2, { type: 'bandpass', f: 1500, slide: 520, q: 3, vol: .3, attack: .02, send: .25 }); tone(430, .24, { slide: -190, vib: 9, vol: .13, send: .4 }); }
```

**`onScale`** · ensemble  
*Plays:* A hit on the Infernal Drake, Giant Spider and Jorogumo.  
*Original sound:* 0.1 s, level ×3.1  
- at 0 s: band of air noise (around) 2100 Hz, 0.04 s long, strong
- at 0 s: buzzy hollow tone 205 Hz sliding down to 115, 0.08 s long, soft, dulled above 900 Hz
- at 0.03 s: muffled noise (below) 800 Hz sweeping down to 220, 0.07 s long, medium

```js
onScale: () => { noise(.04, { type: 'bandpass', f: 2100, q: 1.8, vol: .46 }); tone(205, .08, { type: 'square', slide: -90, vol: .16, lp: 900 }); noise(.07, { t: at(.03), f: 800, slide: 220, vol: .3 }); }
```


## 2. Weight and impacts (what a weapon does when it lands)

**`heavyHit`** · effects  
*Plays:* Under the last blow of a combo, by anybody.  
*Original sound:* 0.26 s  
- at 0 s: pure tone 78 Hz sliding down to 38, 0.26 s long, strong
- at 0 s: muffled noise (below) 900 Hz sweeping down to 130, 0.1 s long, strong
- at 0 s: soft hollow tone 152 Hz sliding down to 68, 0.09 s long, medium

```js
heavyHit: () => { tone(78, .26, { slide: -40, vol: .7 }); noise(.1, { f: 900, slide: 130, vol: .5 }); tone(152, .09, { type: 'triangle', slide: -84, vol: .3 }); }
```

**`heft`** · effects  
*Plays:* Under the last swing of a combo (heavy weapons and the Werewolf).  
*Original sound:* 0.26 s, level ×0.8  
- at 0 s: band of air noise (around) 210 Hz sweeping up to 780, 0.26 s long, strong, swells in over 0.07 s
- at 0 s: pure tone 74 Hz sliding up to 100, 0.22 s long, soft, swells in over 0.06 s

```js
heft: () => { noise(.26, { type: 'bandpass', f: 210, slide: 780, q: .9, vol: .5, attack: .07 }); tone(74, .22, { slide: 26, vol: .2, attack: .06 }); }
```

**`hit`** · effects  
*Plays:* Fallback impact when nothing more specific fits; also the test sound when the volume slider is moved.  
*Original sound:* 0.14 s, level ×4.91  
- at 0 s: muffled noise (below) 1800 Hz sweeping down to 300, 0.12 s long, medium
- at 0 s: buzzy hollow tone 130 Hz sliding down to 60, 0.14 s long, medium, dulled above 600 Hz

```js
hit: () => { noise(.12, { f: 1800, slide: 300, vol: .35 }); tone(130, .14, { type: 'square', slide: -70, vol: .22, lp: 600 }); }
```

**`thump`** · effects  
*Plays:* Knee in a grab, a thrown body crashing into others, Ravage and broom passes, Jack in the Box landing, the Brute's ram hitting a wall, Fighters' victory poses.  
*Original sound:* 0.17 s, level ×3.1  
- at 0 s: muffled noise (below) 1300 Hz sweeping down to 260, 0.09 s long, strong
- at 0 s: soft hollow tone 118 Hz sliding down to 56, 0.17 s long, strong
- at 0.01 s: band of air noise (around) 2300 Hz, 0.05 s long, soft

```js
thump: () => { noise(.09, { f: 1300, slide: 260, vol: .5 }); tone(118, .17, { type: 'triangle', slide: -62, vol: .44 }); noise(.05, { t: at(.012), type: 'bandpass', f: 2300, q: 1.2, vol: .16 }); }
```

**`cut`** · effects  
*Plays:* John's sword hitting (all sword blows, Whirlwind, flying sword); also when you are struck by a sword, sabre, scythe or katana.  
*Original sound:* 0.13 s, level ×3.12  
- at 0 s: thin hiss (above) 3200 Hz, 0.05 s long, medium
- at 0 s: band of air noise (around) 1500 Hz sweeping down to 480, 0.13 s long, strong
- at 0 s: soft hollow tone 168 Hz sliding down to 78, 0.11 s long, medium

```js
cut: () => { noise(.05, { type: 'highpass', f: 3200, vol: .32 }); noise(.13, { type: 'bandpass', f: 1500, slide: 480, q: .8, vol: .42 }); tone(168, .11, { type: 'triangle', slide: -90, vol: .28 }); }
```

**`skillCut`** · effects  
*Plays:* Small flying blades from skills (extra blade waves) hitting.  
*Before Codex:* this was not a separate sound. The game played `cut` here, so it must sound the same as `cut`.

**`crack`** · ensemble  
*Plays:* Jane's rifle butt hitting.  
*Original sound:* 0.1 s, level ×6.52  
- at 0 s: band of air noise (around) 950 Hz, 0.06 s long, strong
- at 0 s: soft hollow tone 200 Hz sliding down to 90, 0.1 s long, medium
- at 0 s: muffled noise (below) 700 Hz sweeping down to 200, 0.1 s long, medium

```js
crack: () => { noise(.06, { type: 'bandpass', f: 950, q: 1.4, vol: .5 }); tone(200, .1, { type: 'triangle', slide: -110, vol: .36 }); noise(.1, { f: 700, slide: 200, vol: .26 }); }
```

**`staffHit`** · ensemble  
*Plays:* Jones's staff hitting.  
*Original sound:* 0.2 s, level ×3.6  
- at 0 s: soft hollow tone 392 Hz sliding down to 242, 0.08 s long, strong
- at 0 s: band of air noise (around) 1250 Hz, 0.04 s long, strong
- at 0 s: pure tone 118 Hz sliding down to 68, 0.12 s long, medium
- at 0 s: pure tone 1760 Hz, 0.2 s long, faint, with echo
- at 0 s: pure tone 2637 Hz, 0.17 s long, faint, with echo

```js
staffHit: () => { tone(392, .08, { type: 'triangle', slide: -150, vol: .4 }); noise(.045, { type: 'bandpass', f: 1250, q: 2.2, vol: .5 }); tone(118, .12, { slide: -50, vol: .3 }); ring([1760, 2637], .2, .02, { send: .3 }); }
```

**`bookThud`** · ensemble  
*Plays:* Jerome's great book landing.  
*Before Codex:* this was not a separate sound. The game played `thump` here, so it must sound the same as `thump`.

**`rake`** · ensemble  
*Plays:* Jracula's claws hitting; also you being clawed by a monkey-sized or cold claw.  
*Original sound:* 0.13 s, level ×2.39  
- at 0 s: band of air noise (around) 2500 Hz sweeping down to 700, 0.1 s long, medium
- at 0 s: soft hollow tone 150 Hz sliding down to 70, 0.1 s long, medium
- at 0.03 s: band of air noise (around) 2500 Hz sweeping down to 700, 0.1 s long, medium

```js
rake: () => { [0, .03].forEach(d => noise(.1, { t: at(d), type: 'bandpass', f: 2500, slide: 700, q: 1, vol: .34 })); tone(150, .1, { type: 'triangle', slide: -80, vol: .26 }); }
```

**`maul`** · ensemble  
*Plays:* Jaggy's claws hitting; you being hit by a big claw.  
*Original sound:* 0.15 s, level ×2.2  
- at 0 s: band of air noise (around) 1500 Hz sweeping down to 380, 0.09 s long, strong
- at 0 s: soft hollow tone 108 Hz sliding down to 50, 0.15 s long, strong
- at 0.03 s: band of air noise (around) 1240 Hz sweeping down to 380, 0.09 s long, strong
- at 0.05 s: band of air noise (around) 980 Hz sweeping down to 380, 0.09 s long, strong

```js
maul: () => { [0, .026, .052].forEach((d, i) => noise(.085, { t: at(d), type: 'bandpass', f: 1500 - i * 260, slide: 380, q: 1.1, vol: .4 })); tone(108, .15, { type: 'triangle', slide: -58, vol: .4 }); }
```

**`wolfStab`** · ensemble  
*Plays:* Jaggy's blows as Werewolf; you being struck by a werewolf.  
*Before Codex:* this was not a separate sound. The game played `maul` here, so it must sound the same as `maul`.

**`clawHit`** · ensemble  
*Plays:* You being struck by a vampire, monkey or Lantern Ghost.  
*Before Codex:* this was not a separate sound. The game played `rake` here, so it must sound the same as `rake`.

**`ripHit`** · ensemble  
*Plays:* You being struck by the clown or a Lurker; also the moment a bleed from Jaggy's claws tears open.  
*Before Codex:* this was not a separate sound. The game played `maul` here, so it must sound the same as `maul`.

**`chop`** · ensemble  
*Plays:* Jragon's axe hitting; you being struck by a bone or axe.  
*Original sound:* 0.25 s, level ×2.44  
- at 0 s: muffled noise (below) 2400 Hz sweeping down to 240, 0.18 s long, strong
- at 0 s: pure tone 86 Hz sliding down to 40, 0.25 s long, strong
- at 0 s: pure tone 910 Hz, 0.2 s long, faint
- at 0 s: pure tone 1430 Hz, 0.17 s long, faint

```js
chop: () => { noise(.18, { f: 2400, slide: 240, vol: .5 }); tone(86, .25, { slide: -46, vol: .5 }); ring([910, 1430], .2, .035); }
```

**`rootChop`** · ensemble  
*Plays:* A held-fast root being hacked; part of Jragon's lava slam.  
*Before Codex:* this was not a separate sound. The game played `chop` here, so it must sound the same as `chop`.

**`nick`** · ensemble  
*Plays:* Juno's kunai hitting; the leaves of Jones's Nature shield.  
*Original sound:* 0.1 s, level ×3.4  
- at 0 s: thin hiss (above) 3400 Hz, 0.04 s long, strong
- at 0 s: pure tone 5200 Hz, 0.1 s long, faint
- at 0.01 s: band of air noise (around) 900 Hz sweeping down to 320, 0.09 s long, medium

```js
nick: () => { noise(.045, { type: 'highpass', f: 3400, vol: .4 }); noise(.09, { t: at(.01), type: 'bandpass', f: 900, slide: 320, q: 1.2, vol: .36 }); ring([5200], .1, .014); }
```

**`pierce`** · ensemble  
*Plays:* Jacques's rapier or a spear thrust going in.  
*Original sound:* 0.12 s, level ×3.1  
- at 0 s: thin hiss (above) 4200 Hz, 0.03 s long, strong
- at 0 s: soft hollow tone 210 Hz sliding down to 90, 0.09 s long, medium
- at 0 s: pure tone 5600 Hz, 0.12 s long, faint
- at 0.01 s: band of air noise (around) 1150 Hz sweeping down to 380, 0.11 s long, strong

```js
pierce: () => { noise(.03, { type: 'highpass', f: 4200, vol: .44 }); noise(.11, { t: at(.012), type: 'bandpass', f: 1150, slide: 380, q: 1.3, vol: .42 }); tone(210, .09, { type: 'triangle', slide: -120, vol: .24 }); ring([5600], .12, .014); }
```

**`hookPierce`** · ensemble  
*Plays:* Jacques's anchor hook running a Frighter through; Jorogumo's legs stabbing you.  
*Before Codex:* this was not a separate sound. The game played `pierce` here, so it must sound the same as `pierce`.

**`bladeStab`** · ensemble  
*Plays:* Jack's long claw arm or Death's scythe catching hold.  
*Before Codex:* this was not a separate sound. The game played `impale` here, so it must sound the same as `impale`.

**`impale`** · ensemble  
*Plays:* A great sword falling from the sky and sticking in the street (Shinigami), and Death Touch.  
*Original sound:* 0.55 s, level ×3.15  
- at 0 s: 5 pure tones together at 1450 Hz, 2310 Hz, 3620 Hz, 5150 Hz, 78 Hz sliding down to 38, longest 0.55 s, strong, with a little echo
- at 0 s: thin hiss (above) 2600 Hz, 0.05 s long, medium
- at 0 s: muffled noise (below) 900 Hz sweeping down to 80, 0.3 s long, strong

```js
impale: () => { ring([1450, 2310, 3620, 5150], .55, .05, { send: .15 }); noise(.05, { type: 'highpass', f: 2600, vol: .3 }); noise(.3, { f: 900, slide: 80, vol: .45 }); tone(78, .32, { slide: -40, vol: .5 }); }
```

**`smack`** · ensemble  
*Plays:* Jasper's clipboard hitting.  
*Original sound:* 0.09 s, level ×2.4  
- at 0 s: thin hiss (above) 2600 Hz, 0.03 s long, strong
- at 0 s: muffled noise (below) 1900 Hz sweeping down to 420, 0.09 s long, strong
- at 0 s: soft hollow tone 230 Hz sliding down to 100, 0.07 s long, medium

```js
smack: () => { noise(.025, { type: 'highpass', f: 2600, vol: .5 }); noise(.09, { f: 1900, slide: 420, vol: .44 }); tone(230, .07, { type: 'triangle', slide: -130, vol: .22 }); }
```

**`till`** · ensemble  
*Plays:* Jackson's hoe hitting.  
*Original sound:* 0.12 s, level ×2.6  
- at 0 s: band of air noise (around) 2600 Hz, 0.03 s long, strong
- at 0 s: muffled noise (below) 1100 Hz sweeping down to 220, 0.12 s long, strong
- at 0 s: soft hollow tone 160 Hz sliding down to 76, 0.11 s long, medium
- at 0 s: soft hollow tone 1650 Hz, 0.12 s long, faint
- at 0 s: soft hollow tone 2480 Hz, 0.1 s long, faint

```js
till: () => { noise(.03, { type: 'bandpass', f: 2600, q: 1.4, vol: .5 }); noise(.12, { f: 1100, slide: 220, vol: .5 }); tone(160, .11, { type: 'triangle', slide: -84, vol: .36 }); ring([1650, 2480], .12, .03, { type: 'triangle' }); }
```

**`lashHit`** · ensemble  
*Plays:* The tip of Jackson's lasso hitting.  
*Original sound:* 0.09 s, level ×2.3  
- at 0 s: thin hiss (above) 2200 Hz, 0.03 s long, strong
- at 0 s: soft hollow tone 240 Hz sliding down to 110, 0.06 s long, soft
- at 0.01 s: band of air noise (around) 1500 Hz sweeping down to 500, 0.08 s long, strong

```js
lashHit: () => { noise(.03, { type: 'highpass', f: 2200, vol: .54 }); noise(.08, { t: at(.01), type: 'bandpass', f: 1500, slide: 500, q: 1.2, vol: .4 }); tone(240, .06, { type: 'triangle', slide: -130, vol: .2 }); }
```

**`anchorHit`** · ensemble  
*Plays:* Jacques's anchor striking somebody.  
*Original sound:* 0.5 s, level ×1.8  
- at 0 s: 4 soft hollow tones together at 410 Hz, 655 Hz, 1130 Hz, 1720 Hz, longest 0.5 s, faint, with a little echo
- at 0 s: muffled noise (below) 1700 Hz sweeping down to 260, 0.08 s long, strong
- at 0 s: pure tone 92 Hz sliding down to 48, 0.24 s long, strong

```js
anchorHit: () => { ring([410, 655, 1130, 1720], .5, .075, { type: 'triangle', send: .12 }); noise(.08, { f: 1700, slide: 260, vol: .5 }); tone(92, .24, { slide: -44, vol: .5 }); }
```

**`blunt`** · effects  
*Plays:* Bare fists of John (while his sword is away); you being punched by a zombie or hit by wood.  
*Original sound:* 0.14 s, level ×3  
- at 0 s: muffled noise (below) 1100 Hz sweeping down to 210, 0.07 s long, strong
- at 0 s: soft hollow tone 124 Hz sliding down to 58, 0.14 s long, strong

```js
blunt: () => { noise(.07, { f: 1100, slide: 210, vol: .5 }); tone(124, .14, { type: 'triangle', slide: -66, vol: .46 }); }
```

**`bluntBig`** · effects  
*Plays:* You being hit by a giant's blow (Grave Giant, Brute, Fallen Deity, the Professor's Monster).  
*Original sound:* 0.3 s  
- at 0 s: muffled noise (below) 900 Hz sweeping down to 110, 0.13 s long, strong
- at 0 s: pure tone 82 Hz sliding down to 36, 0.28 s long, strong
- at 0 s: deep brown rumble 190 Hz, 0.3 s long, strong

```js
bluntBig: () => { noise(.13, { f: 900, slide: 110, vol: .56 }); tone(82, .28, { slide: -46, vol: .64 }); rumble(.3, .4, 190, { attack: .004 }); }
```

**`slap`** · ensemble  
*Plays:* You being hit by a mummy's wrapping, straw arms or a tentacle.  
*Original sound:* 0.12 s, level ×3.7  
- at 0 s: band of air noise (around) 1700 Hz, 0.03 s long, strong
- at 0 s: muffled noise (below) 1200 Hz sweeping down to 240, 0.12 s long, medium
- at 0 s: pure tone 140 Hz sliding down to 90, 0.1 s long, medium

```js
slap: () => { noise(.03, { type: 'bandpass', f: 1700, q: .9, vol: .54 }); noise(.12, { f: 1200, slide: 240, q: 4, vol: .36 }); tone(140, .1, { slide: -50, vol: .28 }); }
```

**`fang`** · ensemble  
*Plays:* You being bitten (hound, toad, magma crawler, jack in the box).  
*Before Codex:* this was not a separate sound. The game played `nip` here, so it must sound the same as `nip`.

**`emberHit`** · ensemble  
*Plays:* A Jragon fireball or fire flask exploding onto a Frighter.  
*Before Codex:* this was not a separate sound. The game played `burn` here, so it must sound the same as `burn`.

**`petBite`** · ensemble  
*Plays:* Jaggy's wolves (or a dog companion) biting a Frighter.  
*Before Codex:* this was not a separate sound. The game played `bite` here, so it must sound the same as `bite`.

**`burn`** · ensemble  
*Plays:* Fire touching somebody: burning ground, beams, fire stacks.  
*Original sound:* 0.25 s, level ×2.52  
- at 0 s: band of air noise (around) 1900 Hz sweeping down to 600, 0.22 s long, medium
- at 0 s: crackle of scattered sharp snaps 2600 Hz, 0.25 s long, strong

```js
burn: () => { noise(.22, { type: 'bandpass', f: 1900, slide: 600, q: .7, vol: .3 }); crackle(.25, .5, 2600); }
```

**`hammerHit`** · ensemble  
*Plays:* The hammer perk striking.  
*Original sound:* 0.4 s, level ×2.1  
- at 0 s: pure tone 740 Hz, 0.4 s long, faint, with a little echo
- at 0 s: pure tone 1480 Hz, 0.35 s long, faint, with a little echo
- at 0 s: pure tone 2217 Hz, 0.3 s long, faint, with a little echo
- at 0 s: soft hollow tone 130 Hz sliding down to 70, 0.13 s long, strong
- at 0 s: band of air noise (around) 1800 Hz, 0.04 s long, strong

```js
hammerHit: () => { ring([740, 1480, 2217], .4, .06, { send: .2 }); tone(130, .13, { type: 'triangle', slide: -60, vol: .5 }); noise(.04, { type: 'bandpass', f: 1800, q: 1, vol: .4 }); }
```

**`holyhit`** · ensemble  
*Plays:* Anything holy landing: Jerome's chant, beam, bolts, the angels' swords, judgement.  
*Original sound:* 0.34 s, level ×3.2  
- at 0 s: band of air noise (around) 1700 Hz sweeping up to 5200, 0.1 s long, medium
- at 0 s: pure tone 1318 Hz, 0.34 s long, faint, with a little echo
- at 0 s: pure tone 1976 Hz, 0.3 s long, faint, with a little echo
- at 0 s: pure tone 2637 Hz, 0.25 s long, faint, with a little echo
- at 0 s: soft hollow tone 150 Hz sliding down to 80, 0.1 s long, medium

```js
holyhit: () => { noise(.1, { type: 'bandpass', f: 1700, slide: 5200, q: .9, vol: .24 }); ring([1318, 1976, 2637], .34, .05, { send: .15 }); tone(150, .1, { type: 'triangle', slide: -70, vol: .24 }); }
```

**`thunk`** · effects  
*Plays:* A crossbow bolt or arrow sticking into somebody.  
*Original sound:* 0.08 s, level ×6.87  
- at 0 s: band of air noise (around) 1150 Hz, 0.05 s long, strong
- at 0 s: soft hollow tone 245 Hz sliding down to 120, 0.08 s long, medium

```js
thunk: () => { noise(.05, { type: 'bandpass', f: 1150, q: 1.2, vol: .46 }); tone(245, .08, { type: 'triangle', slide: -125, vol: .34 }); }
```

**`pock`** · ensemble  
*Plays:* A bullet hitting.  
*Original sound:* 0.08 s, level ×4.07  
- at 0 s: thin hiss (above) 2100 Hz, 0.04 s long, medium
- at 0 s: buzzy hollow tone 330 Hz sliding down to 90, 0.08 s long, medium, dulled above 1300 Hz

```js
pock: () => { noise(.045, { type: 'highpass', f: 2100, vol: .3 }); tone(330, .08, { type: 'square', slide: -240, vol: .24, lp: 1300 }); }
```

**`starHit`** · ensemble  
*Plays:* A shuriken or thrown star hitting.  
*Original sound:* 0.22 s, level ×3.2  
- at 0 s: thin hiss (above) 4200 Hz, 0.03 s long, strong
- at 0 s: pure tone 4700 Hz, 0.22 s long, faint
- at 0 s: pure tone 6900 Hz, 0.19 s long, faint
- at 0.01 s: band of air noise (around) 1200 Hz sweeping down to 500, 0.08 s long, strong

```js
starHit: () => { noise(.03, { type: 'highpass', f: 4200, vol: .5 }); noise(.08, { t: at(.01), type: 'bandpass', f: 1200, slide: 500, q: 1.4, vol: .4 }); ring([4700, 6900], .22, .022); }
```

**`dartHit`** · ensemble  
*Plays:* Juno's blow dart, or poison, sticking in.  
*Original sound:* 0.37 s, level ×2.2  
- at 0 s: thin hiss (above) 3600 Hz, 0.03 s long, strong
- at 0 s: soft hollow tone 260 Hz sliding down to 110, 0.1 s long, medium
- at 0.05 s: narrow whistling air (around) 2100 Hz sweeping down to 800, 0.32 s long, soft, swells in over 0.04 s

```js
dartHit: () => { noise(.03, { type: 'highpass', f: 3600, vol: .45 }); tone(260, .1, { type: 'triangle', slide: -150, vol: .3 }); noise(.32, { t: at(.05), type: 'bandpass', f: 2100, slide: 800, q: 3.2, vol: .2, attack: .04 }); }
```

**`labHit`** · ensemble  
*Plays:* A piece of Jasper's lab junk hitting somebody.  
*Original sound:* 0.1 s, level ×2.6  
- at 0 s: thin hiss (above) 3200 Hz, 0.03 s long, strong
- at 0 s: muffled noise (below) 1500 Hz sweeping down to 300, 0.1 s long, medium
- at 0 s: soft hollow tone 190 Hz sliding down to 100, 0.09 s long, medium

```js
labHit: () => { noise(.03, { type: 'highpass', f: 3200, vol: .4 }); noise(.1, { f: 1500, slide: 300, vol: .38 }); tone(190, .09, { type: 'triangle', slide: -90, vol: .26 }); }
```

**`rockHit`** · effects  
*Plays:* A thrown rock, bone or crockery landing; also in Jackson's victory pose (hoe into the ground).  
*Original sound:* 0.17 s, level ×6.24  
- at 0 s: muffled noise (below) 950 Hz sweeping down to 190, 0.13 s long, strong
- at 0 s: pure tone 105 Hz sliding down to 55, 0.12 s long, medium
- at 0.05 s: band of air noise (around) 1233 Hz, 0.03 s long, soft
- at 0.1 s: band of air noise (around) 1398 Hz, 0.03 s long, soft
- at 0.14 s: band of air noise (around) 1300 Hz, 0.03 s long, soft

```js
rockHit: () => { noise(.13, { f: 950, slide: 190, vol: .42 }); tone(105, .12, { slide: -50, vol: .3 }); [.05, .1, .14].forEach(d => noise(.03, { t: at(d), type: 'bandpass', f: rnd(700, 1700), q: 2, vol: .16 })); }
```

**`ricochet`** · ensemble  
*Plays:* A shot glancing off something it cannot pierce (a shield or claw), and the comic "ding" on the road.  
*Original sound:* 0.35 s, level ×3.4  
- from 0 to 0.35 s: 5 quick bits of pure tone, each about 0.19 s, between 2650 and 6900 Hz, soft
- at 0 s: thin hiss (above) 3800 Hz, 0.03 s long, medium

```js
ricochet: () => { ring([3400, 5120, 6900], .16, .05); noise(.03, { type: 'highpass', f: 3800, vol: .34 }); tone(2650, .34, { t: at(.012), slide: -1500, vol: .16, vib: 34, attack: .006, send: .35 }); tone(3980, .2, { t: at(.012), slide: -2100, vol: .05, attack: .006, send: .3 }); }
```

**`clink`** · ensemble  
*Plays:* A blow bouncing off armour or stone; glass or a bottle knocked; a thrown piece of Jasper's or Jacques's glint; a goblet.  
*Original sound:* 0.26 s, level ×3  
- at 0 s: pure tone 2650 Hz, 0.26 s long, faint
- at 0 s: pure tone 3980 Hz, 0.23 s long, faint
- at 0 s: pure tone 5420 Hz, 0.19 s long, faint
- at 0 s: thin hiss (above) 5200 Hz, 0.03 s long, soft

```js
clink: () => { ring([2650, 3980, 5420], .26, .05, { type: 'sine' }); noise(.025, { type: 'highpass', f: 5200, vol: .2 }); }
```


## 3. Guard, critical hit, body movements (all Fighters)

**`guard`** · effects  
*Plays:* Blocking with a weapon that rings (John, Jane, Jones, Juno, Jragon, Jacques, Jackson, Jupiter). Perk cue.  
*Original sound:* 0.42 s, level ×1.9  
- at 0 s: thin hiss (above) 2600 Hz, 0.04 s long, strong
- at 0 s: 4 pure tones together at 1480 Hz, 2210 Hz, 3390 Hz, 4870 Hz, longest 0.42 s, faint, with a little echo
- at 0 s: soft hollow tone 190 Hz sliding down to 100, 0.09 s long, medium
- at 0 s: band of air noise (around) 900 Hz sweeping down to 300, 0.09 s long, medium

```js
guard: () => { noise(.035, { type: 'highpass', f: 2600, vol: .5 }); ring([1480, 2210, 3390, 4870], .42, .05, { send: .16 }); tone(190, .09, { type: 'triangle', slide: -90, vol: .34 }); noise(.09, { type: 'bandpass', f: 900, slide: 300, q: 1.1, vol: .3 }); }
```

**`guardSoft`** · effects  
*Plays:* Blocking with book, claws, cloak or clipboard (Jerome, Jaggy, Jracula, Jasper); a grab being shaken off.  
*Original sound:* 0.13 s, level ×1.9  
- at 0 s: muffled noise (below) 1100 Hz, 0.1 s long, strong
- at 0 s: soft hollow tone 150 Hz sliding down to 70, 0.13 s long, strong
- at 0 s: band of air noise (around) 1900 Hz, 0.05 s long, medium

```js
guardSoft: () => { noise(.1, { type: 'lowpass', f: 1100, vol: .6 }); tone(150, .13, { type: 'triangle', slide: -80, vol: .5 }); noise(.05, { type: 'bandpass', f: 1900, q: 1.2, vol: .24 }); }
```

**`crit`** · effects  
*Plays:* A critical hit, sometimes a revival moment. Rare and special.  
*Original sound:* 0.52 s, level ×1.35  
- at 0 s: thin hiss (above) 3800 Hz, 0.04 s long, strong
- at 0 s: band of air noise (around) 5200 Hz sweeping down to 900, 0.2 s long, strong
- at 0 s: rough bright tone 210 Hz sliding down to 50, 0.26 s long, medium, dulled above 1500 Hz
- at 0 s: pure tone 64 Hz sliding down to 38, 0.3 s long, strong
- at 0.01 s: pure tone 2790 Hz, 0.5 s long, faint, with a little echo
- at 0.01 s: pure tone 4180 Hz, 0.43 s long, faint, with a little echo
- at 0.01 s: pure tone 5570 Hz, 0.37 s long, faint, with a little echo
- at 0.05 s: muffled noise (below) 700 Hz, 0.14 s long, strong

```js
crit: () => { noise(.04, { type: 'highpass', f: 3800, vol: .6 }); noise(.2, { type: 'bandpass', f: 5200, slide: 900, q: 1.1, vol: .42 }); tone(210, .26, { type: 'sawtooth', slide: -160, vol: .34, lp: 1500 }); tone(64, .3, { slide: -26, vol: .7 }); ring([2790, 4180, 5570], .5, .05, { t: at(.015), send: .25 }); noise(.14, { t: at(.05), type: 'lowpass', f: 700, vol: .5 }); }
```

**`hurt`** · effects  
*Plays:* Under the impact whenever the Fighter takes damage (quiet).  
*Original sound:* 0.25 s, level ×3.99  
- at 0 s: rough bright tone 200 Hz sliding down to 80, 0.25 s long, medium, dulled above 900 Hz
- at 0 s: muffled noise (below) 900 Hz, 0.15 s long, soft

```js
hurt: () => { tone(200, .25, { type: 'sawtooth', slide: -120, vol: .3, lp: 900 }); noise(.15, { f: 900, vol: .2 }); }
```

**`step`** · ensemble  
*Plays:* Footsteps of Fighters (very quiet) and of walking Frighters (quieter, slower for bosses).  
*Before Codex:* Was silent before Codex. There is no original; the recipe below is the first live version.  
*Original sound:* 0.1 s  
- at 0 s: muffled noise (below) 1250 Hz sweeping down to 270, 0.06 s long, strong
- at 0 s: pure tone 149 Hz sliding down to 78, 0.1 s long, medium

```js
step: () => { noise(.064, { f: 1250, slide: 270, vol: .4 }); tone(149, .105, { slide: -71, vol: .32 }); }
```

**`breath`** · ensemble  
*Plays:* The Possessed Doll drawing breath to blow out gas.  
*Before Codex:* Was silent before Codex. There is no original; the recipe below is the first live version.  
*Original sound:* 0.55 s  
- at 0 s: band of air noise (around) 860 Hz sweeping down to 285, 0.55 s long, strong, swells in over 0.07 s
- at 0 s: muffled noise (below) 2300 Hz sweeping down to 900, 0.37 s long, soft, swells in over 0.11 s

```js
breath: () => { noise(.55, { type: 'bandpass', f: 860, slide: 285, q: 1.7, attack: .07, vol: .45 }); noise(.37, { f: 2300, slide: 900, attack: .11, vol: .13 }); }
```

**`jump`** · effects · fixed pitch  
*Plays:* Jump, double jump (higher each time). Fixed pitch.  
*Original sound:* 0.16 s, level ×4.57  
- at 0 s: buzzy hollow tone 260 Hz sliding up to 480, 0.16 s long, soft, dulled above 1500 Hz

```js
jump: () => tone(260, .16, { type: 'square', slide: 220, vol: .1, lp: 1500 })
```

**`leap`** · effects  
*Plays:* Dash, dash jump, big hops of Frighters.  
*Original sound:* 0.25 s, level ×4.34  
- at 0 s: band of air noise (around) 400 Hz sweeping up to 1600, 0.25 s long, medium

```js
leap: () => noise(.25, { type: 'bandpass', f: 400, slide: 1600, vol: .24 })
```

**`fall`** · effects  
*Plays:* A Fighter or a juggled Frighter hitting the ground.  
*Original sound:* 0.3 s, level ×5.18  
- at 0 s: muffled noise (below) 500 Hz sweeping down to 80, 0.3 s long, strong
- at 0 s: pure tone 70 Hz sliding down to 40, 0.3 s long, strong

```js
fall: () => { noise(.3, { f: 500, slide: 80, vol: .4 }); tone(70, .3, { slide: -30, vol: .4 }); }
```

**`die`** · effects  
*Plays:* Any Frighter minion dying (low for big, high for small). Very frequent.  
*Original sound:* 0.4 s, level ×4.48  
- at 0 s: rough bright tone 160 Hz sliding down to 50, 0.4 s long, medium, dulled above 700 Hz
- at 0 s: muffled noise (below) 700 Hz sweeping down to 120, 0.25 s long, medium

```js
die: () => { tone(160, .4, { type: 'sawtooth', slide: -110, vol: .22, lp: 700 }); noise(.25, { f: 700, slide: 120, vol: .25 }); }
```

**`empty`** · effects · fixed pitch  
*Plays:* Button pressed with no ammo, energy or health left; something locked; code refused. Fixed pitch.  
*Original sound:* 0.05 s, level ×9.83  
- at 0 s: buzzy hollow tone 180 Hz, 0.05 s long, soft, dulled above 900 Hz
- at 0 s: thin hiss (above) 4000 Hz, 0.03 s long, faint

```js
empty: () => { tone(180, .05, { type: 'square', vol: .12, lp: 900 }); noise(.03, { type: 'highpass', f: 4000, vol: .08 }); }
```

**`dodge`** · ensemble  
*Plays:* An evade perk makes a blow miss. Perk cue.  
*Original sound:* 0.3 s  
- at 0 s: band of air noise (around) 2600 Hz sweeping down to 2600, 0.16 s long, medium
- at 0 s: pure tone 1320 Hz sliding up to 1740, 0.3 s long, soft, with echo

```js
dodge: () => { noise(.16, { type: 'bandpass', f: 2600, slide: 2600, q: 1.4, vol: .24, attack: .02 }); tone(1320, .3, { type: 'sine', slide: 420, vol: .1, send: .6 }); }
```


## 4. Grabbing and throwing

**`grabReach`** · effects  
*Plays:* The free hand reaching out to grab.  
*Original sound:* 0.16 s, level ×2.2  
- at 0 s: band of air noise (around) 700 Hz sweeping up to 1500, 0.16 s long, medium

```js
grabReach: () => { noise(.16, { type: 'bandpass', f: 700, slide: 1500, q: .8, vol: .3 }); }
```

**`grabHold`** · effects  
*Plays:* The hand closes on somebody; also the start of a throw.  
*Original sound:* 0.15 s, level ×1.6  
- at 0 s: muffled noise (below) 900 Hz, 0.07 s long, strong
- at 0 s: soft hollow tone 130 Hz sliding down to 70, 0.12 s long, strong
- at 0.03 s: band of air noise (around) 2600 Hz sweeping down to -900, 0.12 s long, medium

```js
grabHold: () => { noise(.07, { type: 'lowpass', f: 900, vol: .7 }); tone(130, .12, { type: 'triangle', slide: -60, vol: .5 }); noise(.12, { type: 'bandpass', f: 2600, slide: -900, q: 1.4, vol: .22, t: at(.03) }); }
```

**`throwBody`** · effects  
*Plays:* A held Frighter is thrown; the ball of the road is kicked back.  
*Original sound:* 0.34 s, level ×1.4  
- at 0 s: band of air noise (around) 300 Hz sweeping up to 1700, 0.34 s long, strong
- at 0 s: soft hollow tone 105 Hz sliding down to 65, 0.2 s long, medium

```js
throwBody: () => { noise(.34, { type: 'bandpass', f: 300, slide: 1700, q: .7, vol: .5 }); tone(105, .2, { type: 'triangle', slide: -40, vol: .35 }); }
```

**`grab`** · effects  
*Plays:* Something grabs YOU or pulls a Frighter (tongue, bandage, long arm, a helping hand).  
*Original sound:* 0.25 s, level ×1.62  
- at 0 s: pure tone 900 Hz sliding down to 300, 0.25 s long, soft, wobbling 18 times a second
- at 0 s: band of air noise (around) 1500 Hz, 0.2 s long, soft

```js
grab: () => { tone(900, .25, { slide: -600, vol: .14, vib: 18 }); noise(.2, { type: 'bandpass', f: 1500, vol: .16 }); }
```


## 5. John (swordsman: sword and crossbow)

**`bladeAir`** · ensemble  
*Plays:* Blows 1 and 2 of his sword combo. Very frequent.  
*Before Codex:* this was not a separate sound. The game played `slash` here, so it must sound the same as `slash`.

**`bladeWide`** · ensemble  
*Plays:* Blow 3 of the combo and each turn of the Whirlwind slash (rising in pitch).  
*Before Codex:* this was not a separate sound. The game played `slashBig` here, so it must sound the same as `slashBig`.

**`bladeDive`** · ensemble  
*Plays:* His dash lunge.  
*Before Codex:* this was not a separate sound. The game played `thrust` here, so it must sound the same as `thrust`.

**`airPunch`** · ensemble  
*Plays:* While John's sword is away (thrown): his three bare-fist swings.  
*Before Codex:* this was not a separate sound. The game played `woodSwing` here, so it must sound the same as `woodSwing`.

**`swordThrow`** · effects  
*Plays:* Sword Boomerang: the sword leaves his hand (higher during Sword Flurry).  
*Before Codex:* Had no sound of its own: the game played `slashBig` (a little higher, 1.1) together with `throwBody` (1.3, quieter). Make it that mix.  

**`swordSpin`** · effects  
*Plays:* Every 0.18 s while the thrown sword flies flat like a frisbee.  
*Before Codex:* Had no sound of its own: the game repeated `slash`, higher (1.35) and quiet (0.35).  

**`swordCatch`** · effects  
*Plays:* The sword comes back into his hand.  
*Before Codex:* Had no sound of its own: the game played `clink`, a little lower (0.9), at 0.8 loudness.  

**`unsheathe`** · effects  
*Plays:* John draws his blade (Sword Flurry, victory), Jane-free blade perks, Shinigami and Baron drawing. Perk cue for sword perks.  
*Original sound:* 1.34 s, level ×1.62  
- at 0 s: band of air noise (around) 2300 Hz sweeping up to 7600, 0.36 s long, soft, swells in over 0.22 s
- at 0.24 s: 4 pure tones together at 2637 Hz, 3951 Hz, 5274 Hz, 7040 Hz, longest 1.1 s, faint, with echo

```js
unsheathe: () => { noise(.36, { type: 'bandpass', f: 2300, slide: 7600, q: 1.4, vol: .17, attack: .22 }); ring([2637, 3951, 5274, 7040], 1.1, .045, { t: at(.24), send: .4 }); }
```

**`flurry`** · effects  
*Plays:* A flying blade of Sword Flurry passing; the Shinigami's rapid cuts. Comes in bursts.  
*Original sound:* 0.18 s, level ×3.05  
- at 0 s: band of air noise (around) 1600 Hz sweeping up to 8000, 0.09 s long, medium
- at 0.02 s: pure tone 4200 Hz, 0.16 s long, faint
- at 0.02 s: pure tone 6100 Hz, 0.14 s long, faint

```js
flurry: () => { noise(.09, { type: 'bandpass', f: 1600, slide: 8000, q: 1.2, vol: .24, attack: .015 }); ring([4200, 6100], .16, .02, { t: at(.02) }); }
```

**`crossbow`** · effects  
*Plays:* John fires a bolt.  
*Original sound:* 0.19 s, level ×4.02  
- at 0 s: band of air noise (around) 1900 Hz, 0.03 s long, strong
- at 0 s: soft hollow tone 196 Hz sliding down to 81, 0.14 s long, strong
- at 0.02 s: band of air noise (around) 2700 Hz sweeping down to 850, 0.17 s long, soft

```js
crossbow: () => { noise(.03, { type: 'bandpass', f: 1900, q: 2, vol: .5 }); tone(196, .14, { type: 'triangle', slide: -115, vol: .4 }); noise(.17, { t: at(.02), type: 'bandpass', f: 2700, slide: 850, q: 1, vol: .16 }); }
```

**`special`** · effects · fixed pitch  
*Plays:* The moment the Ultimate of John, Jane, Jacques or Jragon starts (under the shout). Fixed pitch.  
*Original sound:* 0.81 s, level ×2  
- at 0 s: rough bright tone 220 Hz sliding up to 240, 0.6 s long, soft, dulled above 2000 Hz
- at 0 s: band of air noise (around) 300 Hz sweeping up to 3000, 0.5 s long, soft
- at 0.07 s: rough bright tone 277 Hz sliding up to 297, 0.6 s long, soft, dulled above 2000 Hz
- at 0.14 s: rough bright tone 330 Hz sliding up to 350, 0.6 s long, soft, dulled above 2000 Hz
- at 0.21 s: rough bright tone 440 Hz sliding up to 460, 0.6 s long, soft, dulled above 2000 Hz

```js
special: () => { [0, 4, 7, 12].forEach((s, i) => tone(mtof(57 + s), .6, { t: at(i * .07), type: 'sawtooth', vol: .12, lp: 2000, slide: 20 })); noise(.5, { type: 'bandpass', f: 300, slide: 3000, vol: .14 }); }
```

**`cryJohn`** · effects · fixed pitch  
*Plays:* His Ultimate. Fixed pitch.  
*Original sound:* 0.83 s, level ×1.2  
- a synthetic throat, normal adult (size 1), strong, breath mixed in 0.3, overdriven 1.8, echo 0.3. Syllables: at 0 s for 0.12 s "uh-ah" 150→196 Hz; at 0.12 s for 0.55 s "ah" 200→150 Hz.

```js
cryJohn: () => voice([[0, .12, 150, 196, 'y', 'a', .8], [.12, .55, 200, 150, 'a']], { drive: 1.8, breath: .3, vol: .5, send: .3 })
```


## 6. Jane (demon hunter: rifle)

**`rifleAir`** · ensemble  
*Plays:* Her three rifle-butt swings, the start of her spinning kick, victory twirl.  
*Before Codex:* this was not a separate sound. The game played `rifleSwing` here, so it must sound the same as `rifleSwing`.

**`rifleSwing`** · ensemble  
*Plays:* A rifle-like thing twirled in victory poses (Jacques, Jackson).  
*Original sound:* 0.23 s, level ×3.85  
- at 0 s: band of air noise (around) 360 Hz sweeping up to 1500, 0.23 s long, medium, swells in over 0.04 s
- at 0.01 s: buzzy hollow tone 430 Hz, 0.03 s long, faint, dulled above 1500 Hz

```js
rifleSwing: () => { noise(.23, { type: 'bandpass', f: 360, slide: 1500, q: 1.1, vol: .32, attack: .04 }); tone(430, .03, { t: at(.015), type: 'square', vol: .07, lp: 1500 }); }
```

**`rifle`** · ensemble  
*Plays:* Each rifle shot (also a small extra shot from a perk).  
*Original sound:* 0.59 s, level ×2.72  
- at 0 s: muffled noise (below) 9000 Hz sweeping down to 1500, 0.07 s long, strong
- at 0 s: muffled noise (below) 1900 Hz sweeping down to 150, 0.36 s long, medium
- at 0 s: pure tone 132 Hz sliding down to 46, 0.18 s long, strong
- at 0.09 s: muffled noise (below) 720 Hz sweeping down to 160, 0.5 s long, soft, with echo

```js
rifle: () => { noise(.07, { f: 9000, slide: 1500, vol: .5 }); noise(.36, { f: 1900, slide: 150, vol: .38 }); tone(132, .18, { slide: -86, vol: .45 }); noise(.5, { t: at(.09), f: 720, slide: 160, vol: .1, send: .3 }); }
```

**`machinegun`** · ensemble  
*Plays:* Each shot during Golden Gun, many a second.  
*Original sound:* 0.1 s, level ×4.02  
- at 0 s: muffled noise (below) 7200 Hz sweeping down to 1200, 0.05 s long, strong
- at 0 s: buzzy hollow tone 155 Hz sliding down to 60, 0.08 s long, medium, dulled above 750 Hz
- at 0.05 s: pure tone 2350 Hz sliding down to 2050, 0.05 s long, faint

```js
machinegun: () => { noise(.05, { f: 7200, slide: 1200, vol: .42 }); tone(155, .08, { type: 'square', slide: -95, vol: .28, lp: 750 }); tone(2350, .05, { t: at(.05), slide: -300, vol: .02 }); }
```

**`lever`** · ensemble  
*Plays:* Golden Gun starts: she racks the rifle. Perk cue for gun perks.  
*Original sound:* 0.38 s, level ×2.69  
- at 0 s: band of air noise (around) 2300 Hz, 0.04 s long, strong
- at 0 s: buzzy hollow tone 310 Hz, 0.03 s long, soft, dulled above 1700 Hz
- at 0.14 s: band of air noise (around) 1500 Hz, 0.04 s long, strong
- at 0.14 s: buzzy hollow tone 240 Hz, 0.03 s long, soft, dulled above 1700 Hz
- at 0.34 s: band of air noise (around) 2600 Hz, 0.04 s long, strong
- at 0.34 s: buzzy hollow tone 360 Hz, 0.03 s long, soft, dulled above 1700 Hz

```js
lever: () => { [[0, 2300, 310], [.14, 1500, 240], [.34, 2600, 360]].forEach(([d, f, g]) => { noise(.035, { t: at(d), type: 'bandpass', f, q: 2.6, vol: .5 }); tone(g, .03, { t: at(d), type: 'square', vol: .12, lp: 1700 }); }); }
```

**`grenade`** · ensemble  
*Plays:* She throws a grenade.  
*Original sound:* 0.27 s, level ×1.76  
- at 0 s: pure tone 2900 Hz, 0.1 s long, faint
- at 0 s: pure tone 4300 Hz, 0.09 s long, faint
- at 0 s: band of air noise (around) 2600 Hz, 0.03 s long, medium
- at 0.05 s: band of air noise (around) 420 Hz sweeping up to 1500, 0.22 s long, medium, swells in over 0.06 s

```js
grenade: () => { ring([2900, 4300], .1, .06); noise(.025, { type: 'bandpass', f: 2600, q: 2.4, vol: .3 }); noise(.22, { t: at(.05), type: 'bandpass', f: 420, slide: 1500, q: 1.1, vol: .3, attack: .06 }); }
```

**`slide`** · ensemble  
*Plays:* Her dash: sliding in boot first.  
*Original sound:* 0.38 s, level ×1.7  
- at 0 s: band of air noise (around) 2100 Hz sweeping down to 700, 0.38 s long, medium, swells in over 0.03 s
- at 0 s: crackle of scattered sharp snaps 1500 Hz, 0.36 s long, strong
- at 0.1 s: pure tone 150 Hz sliding down to 70, 0.14 s long, medium

```js
slide: (i % 2 ? -110 : 190) * (1 - i * .15), vol: .34 - i * .05 })); noise(.06, { type: 'highpass', f: 2400, vol: .3 }); voice([[.05, .4, 300, 640, 'a', 'i']], { size: 1.1, growl: 57, rattle: .8, breath: 1.2, drive: 2.4, jit: 60, vol: .36, send: .3 }); }
```

**`deepKick`** · ensemble  
*Plays:* Her slide kick and spinning kick hitting.  
*Before Codex:* this was not a separate sound. The game played `thump` here, so it must sound the same as `thump`.

**`kickwhirl`** · ensemble  
*Plays:* Each turn of her spinning kick (rising in pitch).  
*Original sound:* 0.24 s, level ×2.2  
- at 0 s: band of air noise (around) 380 Hz sweeping up to 1500, 0.24 s long, strong, swells in over 0.07 s
- at 0.09 s: soft hollow tone 110 Hz sliding down to 70, 0.12 s long, medium

```js
kickwhirl: () => { noise(.24, { type: 'bandpass', f: 380, slide: 1500, q: 1.1, vol: .5, attack: .07 }); tone(110, .12, { t: at(.09), type: 'triangle', slide: -40, vol: .24 }); }
```

**`cryJane`** · ensemble · fixed pitch  
*Plays:* Her Ultimate. Fixed pitch.  
*Original sound:* 0.47 s, level ×0.8  
- a synthetic throat, small or high (size 1.24), strong, rattling growl at 58 Hz, breath mixed in 0.75, overdriven 3.4, echo 0.18. Syllables: at 0 s for 0.04 s "eh-ah" 300→470 Hz; at 0.04 s for 0.2 s "ah" 500→455 Hz; at 0.24 s for 0.07 s "ah-uh" 440→300 Hz. Plus 1 short s/k noises.

```js
cryJane: () => voice([[0, .045, 300, 470, 'e', 'a', .9], [.045, .2, 500, 455, 'a', 'a', 1], [.245, .07, 440, 300, 'a', 'y', .7]], { size: 1.24, breath: .75, drive: 3.4, jit: 34, growl: 58, rattle: .22, wide: 14, vol: .5, send: .18, hiss: [[0, .05, 2300, .32]] })
```


## 7. Jones (sorcerer: staff and gauntlet)

**`staff`** · ensemble  
*Plays:* Staff blows 1 and 2, higher/lower.  
*Original sound:* 0.27 s, level ×2.56  
- at 0 s: band of air noise (around) 430 Hz sweeping up to 1750, 0.27 s long, medium, swells in over 0.05 s
- at 0 s: pure tone 520 Hz sliding up to 760, 0.24 s long, faint, swells in over 0.04 s, wobbling 9 times a second

```js
staff: () => { noise(.27, { type: 'bandpass', f: 430, slide: 1750, q: 1.6, vol: .34, attack: .05 }); tone(520, .24, { slide: 240, vib: 9, vol: .05, attack: .04 }); }
```

**`staffBig`** · ensemble  
*Plays:* His third staff blow.  
*Original sound:* 0.48 s, level ×2.24  
- at 0 s: band of air noise (around) 320 Hz sweeping up to 1500, 0.28 s long, strong, swells in over 0.08 s
- at 0.08 s: pure tone 660 Hz sliding up to 990, 0.4 s long, faint, wobbling 9 times a second, with echo
- at 0.08 s: pure tone 990 Hz sliding up to 1320, 0.4 s long, faint, wobbling 9 times a second, with echo

```js
staffBig: () => { noise(.28, { type: 'bandpass', f: 320, slide: 1500, q: 1.3, vol: .4, attack: .08 }); [660, 990].forEach((f, i) => tone(f, .4, { t: at(.08), slide: 330, vib: 9, vol: .05 - i * .015, send: .3 })); }
```

**`bolt`** · ensemble  
*Plays:* His ranged Energy bolt leaving; also the angels' and skills' bolts.  
*Original sound:* 0.18 s, level ×2.12  
- at 0 s: pure tone 980 Hz sliding down to 460, 0.18 s long, soft, wobbling 40 times a second
- at 0 s: soft hollow tone 1500 Hz sliding down to 800, 0.1 s long, soft
- at 0 s: thin hiss (above) 4200 Hz, 0.12 s long, faint

```js
bolt: () => { tone(980, .18, { slide: -520, vol: .2, vib: 40 }); tone(1500, .1, { type: 'triangle', slide: -700, vol: .1 }); noise(.12, { type: 'highpass', f: 4200, vol: .06 }); }
```

**`fizz`** · ensemble  
*Plays:* A magic bolt, Spell Sword, frost, chain spark or ink burst dissolving on somebody.  
*Original sound:* 0.15 s, level ×2.92  
- at 0 s: thin hiss (above) 3600 Hz sweeping down to 1500, 0.15 s long, soft
- at 0 s: pure tone 1250 Hz sliding down to 400, 0.14 s long, soft, wobbling 45 times a second

```js
fizz: () => { noise(.15, { type: 'highpass', f: 3600, slide: 1500, vol: .15 }); tone(1250, .14, { slide: -850, vib: 45, vol: .16 }); }
```

**`palm`** · ensemble  
*Plays:* Gauntlet dash punch; Tornado blast release.  
*Original sound:* 0.42 s, level ×1.19  
- at 0 s: band of air noise (around) 320 Hz sweeping up to 2200, 0.2 s long, medium, swells in over 0.06 s
- at 0.08 s: 4 pure tones together at 96 Hz sliding down to 46, 660 Hz sliding down to 363, 990 Hz sliding down to 544, 1490 Hz sliding down to 820, longest 0.34 s, strong
- at 0.08 s: crackle of scattered sharp snaps 3600 Hz, 0.22 s long, strong

```js
palm: () => { noise(.2, { type: 'bandpass', f: 320, slide: 2200, q: 1, vol: .36, attack: .06 }); tone(96, .34, { t: at(.08), slide: -50, vol: .4 }); [660, 990, 1490].forEach((f, i) => tone(f, .32, { t: at(.08), slide: -f * .45, vib: 22, vol: .07 - i * .015, send: .25 })); crackle(.22, .7, 3600, { t: at(.08), q: .4 }); }
```

**`skyStrike`** · ensemble  
*Plays:* His Lightning Special: the gauntlet hits the ground.  
*Before Codex:* this was not a separate sound. The game played `strike` here, so it must sound the same as `strike`.

**`cast`** · ensemble  
*Plays:* He casts a spell (ranged tornado start; Fireball, others); also the stranger on the road blessing you, and the default perk cue.  
*Original sound:* 0.55 s, level ×1.27  
- at 0 s: pure tone 330 Hz sliding up to 990, 0.55 s long, soft, swells in over 0.2 s, wobbling 8 times a second, with echo
- at 0 s: pure tone 495 Hz sliding up to 1485, 0.55 s long, faint, swells in over 0.2 s, wobbling 8 times a second, with echo
- at 0 s: band of air noise (around) 800 Hz sweeping up to 4300, 0.5 s long, soft, swells in over 0.26 s

```js
cast: () => { [330, 495].forEach((f, i) => tone(f, .55, { slide: f * 2, vib: 8, vol: .13 - i * .04, attack: .2, send: .3 })); noise(.5, { type: 'bandpass', f: 800, slide: 4300, q: 1.5, vol: .13, attack: .26 }); }
```

**`energySword`** · ensemble  
*Plays:* Spell Sword swings (three pitches), and its start.  
*Original sound:* 0.39 s, level ×1.62  
- at 0 s: rough bright tone 138 Hz sliding up to 268, 0.32 s long, soft, swells in over 0.03 s, wobbling 34 times a second, dulled above 1900 Hz
- at 0 s: rough bright tone 142 Hz sliding up to 272, 0.32 s long, soft, swells in over 0.03 s, wobbling 34 times a second, dulled above 1900 Hz
- at 0 s: band of air noise (around) 1100 Hz sweeping up to 5400, 0.24 s long, soft, swells in over 0.04 s
- at 0.05 s: pure tone 1760 Hz, 0.34 s long, faint
- at 0.05 s: pure tone 2640 Hz, 0.3 s long, faint

```js
energySword: () => { [138, 142].forEach(f => tone(f, .32, { type: 'sawtooth', slide: 130, vib: 34, vol: .15, lp: 1900, attack: .03 })); noise(.24, { type: 'bandpass', f: 1100, slide: 5400, q: 1.2, vol: .2, attack: .04 }); ring([1760, 2640], .34, .035, { t: at(.05) }); }
```

**`fireball`** · ensemble  
*Plays:* Jones's or Jragon's fireball fired; bosses breathing fire; fire spin; flamethrower burst.  
*Original sound:* 0.6 s, level ×1.73  
- at 0 s: muffled noise (below) 300 Hz sweeping up to 2300, 0.5 s long, strong, swells in over 0.07 s
- at 0 s: deep brown rumble 220 Hz, 0.5 s long, strong
- at 0 s: pure tone 82 Hz sliding up to 132, 0.45 s long, medium
- at 0 s: crackle of scattered sharp snaps 2200 Hz, 0.6 s long, strong, swells in over 0.05 s

```js
fireball: () => { noise(.5, { f: 300, slide: 2300, vol: .55, attack: .07 }); rumble(.5, .5, 220); tone(82, .45, { slide: 50, vol: .26 }); crackle(.6, .6, 2200, { attack: .05 }); }
```

**`blizzard`** · ensemble  
*Plays:* Blizzard spell: everything on screen freezes over.  
*Original sound:* 2.6 s, level ×1.18  
- at 0 s: narrow whistling air (around) 640 Hz sweeping up to 1700, 2.6 s long, strong, swells in over 0.8 s
- at 0 s: thin hiss (above) 5200 Hz, 2 s long, faint, swells in over 0.4 s
- at 0 s: pure tone 1047 Hz, 0.8 s long, soft, with echo
- at 0.07 s: pure tone 1568 Hz, 0.8 s long, soft, with echo
- at 0.14 s: pure tone 2093 Hz, 0.8 s long, soft, with echo
- at 0.21 s: pure tone 3136 Hz, 0.8 s long, soft, with echo

```js
blizzard: () => { noise(2.6, { type: 'bandpass', f: 640, slide: 1700, q: 3, vol: .42, attack: .8 }); noise(2, { type: 'highpass', f: 5200, vol: .07, attack: .4 }); [0, 7, 12, 19].forEach((n, i) => tone(mtof(84 + n), .8, { t: at(i * .07), vol: .1, send: .35 })); }
```

**`frost`** · ensemble  
*Plays:* Each tick while the blizzard bites; frost perk. Perk cue.  
*Original sound:* 0.33 s, level ×1.64  
- at 0 s: pure tone 2124 Hz, 0.28 s long, faint, with a little echo
- at 0 s: thin hiss (above) 6000 Hz, 0.16 s long, faint
- at 0.05 s: pure tone 2156 Hz, 0.28 s long, faint, with a little echo

```js
frost: () => { [0, 5].forEach((n, i) => tone(mtof(rnd(91, 98) + n), .28, { t: at(i * .05), vol: .05, send: .2 })); noise(.16, { type: 'highpass', f: 6000, vol: .06 }); }
```

**`earthRoll`** · ensemble  
*Plays:* Earthquake spell.  
*Before Codex:* this was not a separate sound. The game played `quake` here, so it must sound the same as `quake`.

**`nature`** · ensemble  
*Plays:* Nature shield spell; the stranger's blessing.  
*Original sound:* 0.9 s, level ×2.6  
- at 0 s: 4 pure tones together at 523 Hz, 784 Hz, 1046 Hz, 1568 Hz, longest 0.9 s, faint, with echo
- at 0 s: band of air noise (around) 2600 Hz sweeping up to 4200, 0.7 s long, soft, swells in over 0.1 s
- at 0 s: soft hollow tone 262 Hz sliding up to 392, 0.6 s long, soft, swells in over 0.05 s
- at 0.2 s: thin hiss (above) 4200 Hz, 0.4 s long, soft, swells in over 0.06 s

```js
nature: () => { ring([523, 784, 1046, 1568], .9, .05, { send: .4 }); noise(.7, { type: 'bandpass', f: 2600, slide: 4200, q: 1.1, vol: .18, attack: .1 }); noise(.4, { t: at(.2), type: 'highpass', f: 4200, vol: .1, attack: .06 }); tone(262, .6, { type: 'triangle', slide: 130, vol: .2, attack: .05 }); }
```

**`tornado`** · ensemble  
*Plays:* Tornado blast travelling.  
*Original sound:* 1 s, level ×2  
- at 0 s: band of air noise (around) 320 Hz sweeping up to 1500, 1 s long, strong, swells in over 0.12 s
- at 0 s: pure tone 70 Hz sliding up to 110, 0.6 s long, medium, swells in over 0.06 s
- at 0.08 s: band of air noise (around) 900 Hz sweeping down to 260, 0.8 s long, strong, swells in over 0.1 s

```js
tornado: () => { noise(1, { type: 'bandpass', f: 320, slide: 1500, q: .9, vol: .6, attack: .12 }); noise(.8, { t: at(.08), type: 'bandpass', f: 900, slide: 260, q: 2.2, vol: .4, attack: .1 }); tone(70, .6, { slide: 40, vol: .3, attack: .06 }); }
```

**`gustHit`** · ensemble  
*Plays:* Wind hitting somebody (tornado, wolf howl).  
*Original sound:* 0.16 s, level ×2.1  
- at 0 s: band of air noise (around) 700 Hz sweeping down to 260, 0.16 s long, strong
- at 0 s: pure tone 120 Hz sliding down to 60, 0.14 s long, strong

```js
gustHit: () => { noise(.16, { type: 'bandpass', f: 700, slide: 260, q: .9, vol: .6 }); tone(120, .14, { slide: -60, vol: .4 }); }
```

**`ray`** · ensemble  
*Plays:* Arcane laser (and the Fallen Deity's and Reaper-like beams).  
*Original sound:* 0.8 s  
- at 0 s: 4 rough bright tones together at 196 Hz, 294 Hz, 392 Hz, 588 Hz, longest 0.8 s, faint, wobbling 16 times a second, dulled above 2600 Hz
- at 0 s: pure tone 1500 Hz sliding down to 400, 0.3 s long, soft
- at 0 s: pure tone 66 Hz sliding down to 42, 0.7 s long, strong
- at 0 s: band of air noise (around) 2600 Hz sweeping down to 900, 0.7 s long, medium

```js
ray: () => { [196, 294, 392, 588].forEach(f => tone(f, .8, { type: 'sawtooth', vol: .08, lp: 2600, vib: 16 })); tone(1500, .3, { slide: -1100, vol: .14 }); noise(.7, { type: 'bandpass', f: 2600, slide: 900, q: 1.2, vol: .26 }); tone(66, .7, { slide: -24, vol: .5 }); }
```

**`lightbeam`** · ensemble  
*Plays:* Jerome's Holy Beam; a bright layer under the Arcane laser.  
*Original sound:* 1 s, level ×2  
- at 0 s: 5 pure tones together at 1046 Hz, 1568 Hz, 2093 Hz, 3136 Hz, 74 Hz sliding down to 54, longest 1 s, strong, with echo
- at 0 s: rough bright tone 523 Hz sliding up to 583, 0.55 s long, soft, dulled above 2600 Hz
- at 0 s: soft hollow tone 784 Hz sliding up to 874, 0.55 s long, soft
- at 0 s: band of air noise (around) 3200 Hz sweeping up to 5200, 0.5 s long, medium

```js
lightbeam: () => { ring([1046, 1568, 2093, 3136], 1, .05, { send: .45 }); tone(523, .55, { type: 'sawtooth', slide: 60, vol: .12, lp: 2600, attack: .02 }); tone(784, .55, { type: 'triangle', slide: 90, vol: .16, attack: .02 }); noise(.5, { type: 'bandpass', f: 3200, slide: 5200, q: 1.2, vol: .22, attack: .02 }); tone(74, .4, { slide: -20, vol: .4 }); }
```

**`cryJones`** · ensemble · fixed pitch  
*Plays:* His Ultimate. Fixed pitch.  
*Original sound:* 1.26 s, level ×1.8  
- a synthetic throat, normal adult (size 0.95), strong, breath mixed in 0.5, vibrato 6 Hz, a fifth above mixed in 0.2, echo 0.7. Syllables: at 0 s for 0.22 s "eh-oh" 118→124 Hz; at 0.26 s for 0.2 s "ah" 132→128 Hz; at 0.5 s for 0.6 s "oo-oh" 150→104 Hz.

```js
cryJones: () => voice([[0, .22, 118, 124, 'e', 'o'], [.26, .2, 132, 128, 'a'], [.5, .6, 150, 104, 'u', 'o']], { size: .95, breath: .5, vib: 6, vibd: 40, fifth: .2, vol: .46, send: .7 })
```


## 8. Jaggy (wolf man: claws and wolves)

**`claw`** · ensemble  
*Plays:* His claw swings; Jracula-like skill swipes; his victory swipe. Perk cue for claw perks.  
*Original sound:* 0.2 s, level ×1.33  
- at 0 s: band of air noise (around) 2500 Hz sweeping up to 5400, 0.13 s long, medium
- at 0 s: band of air noise (around) 500 Hz sweeping up to 1300, 0.13 s long, soft
- at 0.03 s: band of air noise (around) 2950 Hz sweeping up to 5400, 0.13 s long, medium
- at 0.07 s: band of air noise (around) 3400 Hz sweeping up to 5400, 0.13 s long, medium

```js
claw: () => { [0, .034, .068].forEach((d, i) => noise(.13, { t: at(d), type: 'bandpass', f: 2500 + i * 450, slide: 5400, q: 2.2, vol: .34, attack: .01 })); noise(.13, { type: 'bandpass', f: 500, slide: 1300, vol: .13 }); }
```

**`clawBig`** · ensemble  
*Plays:* Werewolf-form swings; big claws of werewolves, the Drake, the clown, Gargoyle and Lurker.  
*Original sound:* 0.3 s, level ×1.44  
- at 0 s: band of air noise (around) 1400 Hz sweeping up to 3500, 0.17 s long, medium
- at 0 s: rough bright tone 96 Hz sliding down to 74, 0.3 s long, soft, wobbling 28 times a second, dulled above 700 Hz
- at 0.04 s: band of air noise (around) 1660 Hz sweeping up to 3500, 0.17 s long, medium
- at 0.08 s: band of air noise (around) 1920 Hz sweeping up to 3500, 0.17 s long, medium
- at 0.11 s: band of air noise (around) 2180 Hz sweeping up to 3500, 0.17 s long, medium

```js
clawBig: () => { [0, .038, .076, .114].forEach((d, i) => noise(.17, { t: at(d), type: 'bandpass', f: 1400 + i * 260, slide: 3500, q: 1.6, vol: .36, attack: .012 })); tone(96, .3, { type: 'sawtooth', slide: -22, vib: 28, vol: .2, lp: 700 }); }
```

**`pounce`** · ensemble  
*Plays:* His dash pounce and Ravage leap; beasts and hounds leaping.  
*Original sound:* 0.34 s, level ×3.57  
- at 0 s: band of air noise (around) 380 Hz sweeping up to 1700, 0.28 s long, medium
- at 0 s: rough bright tone 112 Hz sliding up to 158, 0.34 s long, soft, swells in over 0.04 s, wobbling 27 times a second, dulled above 760 Hz

```js
pounce: () => { noise(.28, { type: 'bandpass', f: 380, slide: 1700, vol: .28 }); tone(112, .34, { type: 'sawtooth', slide: 46, vib: 27, vol: .2, lp: 760, attack: .04 }); }
```

**`charge`** · ensemble  
*Plays:* Jragon's shoulder charge and similar rushes.  
*Original sound:* 0.42 s, level ×2.54  
- at 0 s: pure tone 74 Hz sliding down to 36, 0.2 s long, strong
- at 0 s: muffled noise (below) 620 Hz sweeping down to 110, 0.12 s long, medium
- at 0 s: band of air noise (around) 240 Hz sweeping up to 1250, 0.42 s long, strong, swells in over 0.16 s
- at 0 s: rough bright tone 92 Hz sliding down to 72, 0.4 s long, soft, swells in over 0.05 s, wobbling 24 times a second, dulled above 620 Hz
- at 0.11 s: pure tone 74 Hz sliding down to 36, 0.2 s long, strong
- at 0.11 s: muffled noise (below) 620 Hz sweeping down to 110, 0.12 s long, medium

```js
charge: () => { [0, .11].forEach(d => { tone(74, .2, { t: at(d), slide: -38, vol: .45 }); noise(.12, { t: at(d), f: 620, slide: 110, vol: .36 }); }); noise(.42, { type: 'bandpass', f: 240, slide: 1250, q: .8, vol: .42, attack: .16 }); tone(92, .4, { type: 'sawtooth', slide: -20, vib: 24, vol: .2, lp: 620, attack: .05 }); }
```

**`wolfCommand`** · ensemble  
*Plays:* Ranged button: he whistles a wolf to attack.  
*Before Codex:* this was not a separate sound. The game played `whistle` here, so it must sound the same as `whistle`.

**`packHowl`** · ensemble  
*Plays:* Jaggy's Ultimate: turning into a werewolf.  
*Before Codex:* this was not a separate sound. The game played `howl` here, so it must sound the same as `howl`.

**`wolfhowl`** · ensemble  
*Plays:* The ghost-wolf perk rises (played high). Fixed feel.  
*Original sound:* 1.62 s, level ×0.75  
- a synthetic throat, normal adult (size 0.98), strong, breath mixed in 0.34, vibrato 5.4 Hz, overdriven 1.5, echo 0.85, soft hollow tone. Syllables: at 0 s for 0.34 s "oo-oh" 235→520 Hz; at 0.34 s for 0.62 s "oh-oo" 560→588 Hz; at 0.96 s for 0.5 s "oo" 580→330 Hz.
- at 0 s: pure tone 235 Hz sliding up to 520, 0.34 s long, soft, swells in over 0.1 s, with echo
- at 0.34 s: pure tone 560 Hz sliding up to 588, 0.7 s long, soft, swells in over 0.05 s, wobbling 5.4 times a second, with echo
- at 0.98 s: pure tone 588 Hz sliding down to 338, 0.5 s long, soft, swells in over 0.04 s, with echo

```js
wolfhowl: () => { voice([[0, .34, 235, 520, 'u', 'o', .8], [.34, .62, 560, 588, 'o', 'u', 1], [.96, .5, 580, 330, 'u', 'u', .7]], { size: .98, type: 'triangle', breath: .34, vib: 5.4, vibd: 22, jit: 24, drive: 1.5, body: .8, vol: .62, send: .85 }); tone(235, .34, { slide: 285, vol: .1, attack: .1, send: .5 }); tone(560, .7, { t: at(.34), slide: 28, vol: .15, vib: 5.4, attack: .05, send: .7 }); tone(588, .5, { t: at(.98), slide: -250, vol: .1, attack: .04, send: .7 }); }
```

**`howl`** · ensemble  
*Plays:* The Alpha Wolf's and Fallen Deity's great howl moments.  
*Original sound:* 1.3 s, level ×0.96  
- at 0 s: rough bright tone 300 Hz sliding up to 630, 1.3 s long, medium, swells in over 0.35 s, wobbling 6 times a second, dulled above 1600 Hz
- at 0 s: pure tone 450 Hz sliding up to 670, 1.3 s long, soft, swells in over 0.4 s, wobbling 6 times a second

```js
howl: () => { tone(300, 1.3, { type: 'sawtooth', slide: 330, vol: .22, lp: 1600, attack: .35, vib: 6 }); tone(450, 1.3, { slide: 220, vol: .15, attack: .4, vib: 6 }); }
```

**`gale`** · ensemble  
*Plays:* Wolf's Howl Special (the shout wave) and the Alpha Wolf's claw wave.  
*Original sound:* 0.95 s  
- at 0 s: band of air noise (around) 380 Hz sweeping up to 2400, 0.95 s long, strong, swells in over 0.1 s
- at 0 s: thin hiss (above) 2600 Hz, 0.7 s long, soft, swells in over 0.12 s
- at 0 s: rough bright tone 210 Hz sliding up to 400, 0.8 s long, soft, swells in over 0.06 s, wobbling 9 times a second, dulled above 1100 Hz
- at 0 s: deep brown rumble 220 Hz, 0.7 s long, strong

```js
gale: () => { noise(.95, { type: 'bandpass', f: 380, slide: 2400, q: .9, vol: .5, attack: .1 }); noise(.7, { type: 'highpass', f: 2600, vol: .1, attack: .12 }); tone(210, .8, { type: 'sawtooth', slide: 190, vol: .16, lp: 1100, attack: .06, vib: 9 }); rumble(.7, .5, 220); }
```

**`cryJaggy`** · ensemble · fixed pitch  
*Plays:* His Ultimate start shout. Fixed pitch.  
*Original sound:* 1.11 s, level ×0.8  
- a synthetic throat, large (size 0.76), strong, rattling growl at 29 Hz, breath mixed in 0.8, an octave below mixed in 0.4, overdriven 3, echo 0.25. Syllables: at 0 s for 0.2 s "oh-ah" 92→170 Hz; at 0.2 s for 0.75 s "ah-oh" 176→88 Hz.

```js
cryJaggy: () => voice([[0, .2, 92, 170, 'o', 'a'], [.2, .75, 176, 88, 'a', 'o']], { size: .76, growl: 29, rattle: .8, sub: .4, breath: .8, drive: 3, jit: 60, vol: .6, send: .25 })
```


## 9. Jerome (exorcist: a very heavy book)

**`bookAir`** · ensemble  
*Plays:* His first two book swings.  
*Before Codex:* this was not a separate sound. The game played `book` here, so it must sound the same as `book`.

**`book`** · ensemble  
*Plays:* A page turning in the Compendium (the book in the main menu); Jones's victory pose.  
*Original sound:* 0.35 s, level ×2.5  
- at 0 s: band of air noise (around) 340 Hz sweeping up to 1500, 0.24 s long, strong, swells in over 0.05 s
- at 0.04 s: band of air noise (around) 2400 Hz, 0.03 s long, soft
- at 0.05 s: pure tone 784 Hz, 0.3 s long, faint, with a little echo
- at 0.07 s: band of air noise (around) 2400 Hz, 0.03 s long, soft
- at 0.1 s: band of air noise (around) 2400 Hz, 0.03 s long, soft

```js
book: () => { noise(.24, { type: 'bandpass', f: 340, slide: 1500, q: 1.1, vol: .4, attack: .05 }); [0, .03, .055].forEach(d => noise(.03, { t: at(.04 + d), type: 'bandpass', f: 2400, q: 1.4, vol: .1 })); tone(784, .3, { t: at(.05), vol: .03, send: .2 }); }
```

**`bookBig`** · ensemble  
*Plays:* Jerome's third, overhead swing; the Compendium's cover opening or closing.  
*Original sound:* 0.72 s, level ×1.9  
- from 0 to 0.3 s: 5 quick bits of band of air noise (around), each about 0.08 s, between 260 and 2100 Hz, strong, swells in over 0.09 s
- at 0.12 s: pure tone 523 Hz, 0.6 s long, faint, with echo
- at 0.12 s: pure tone 784 Hz, 0.6 s long, faint, with echo
- at 0.12 s: pure tone 1046 Hz, 0.6 s long, faint, with echo

```js
bookBig: () => { noise(.3, { type: 'bandpass', f: 260, slide: 1300, q: 1, vol: .46, attack: .09 }); [0, .03, .06, .09].forEach(d => noise(.03, { t: at(.05 + d), type: 'bandpass', f: 2100, q: 1.4, vol: .11 })); [523, 784, 1046].forEach((f, i) => tone(f, .6, { t: at(.12), vol: .05 - i * .012, send: .3 })); }
```

**`holybolt`** · ensemble  
*Plays:* His ranged Holy bolt.  
*Original sound:* 0.3 s, level ×1.7  
- at 0 s: soft hollow tone 988 Hz sliding down to 568, 0.16 s long, medium
- at 0 s: pure tone 1976 Hz, 0.3 s long, faint, with a little echo
- at 0 s: pure tone 2960 Hz, 0.26 s long, faint, with a little echo
- at 0 s: band of air noise (around) 2400 Hz sweeping down to 900, 0.13 s long, soft

```js
holybolt: () => { tone(988, .16, { type: 'triangle', slide: -420, vol: .3 }); ring([1976, 2960], .3, .035, { send: .2 }); noise(.13, { type: 'bandpass', f: 2400, slide: 900, q: 1.4, vol: .2 }); }
```

**`holy`** · ensemble  
*Plays:* Judgement, ankh, blessing, angel perks. Perk cue.  
*Original sound:* 0.8 s, level ×1.13  
- at 0 s: 5 pure tones together at 1046 Hz, 1568 Hz, 2093 Hz, 3136 Hz, 196 Hz sliding down to 126, longest 0.8 s, medium, with echo
- at 0 s: band of air noise (around) 1200 Hz sweeping up to 6400, 0.34 s long, medium, swells in over 0.03 s

```js
holy: () => { ring([1046, 1568, 2093, 3136], .8, .07, { send: .35 }); noise(.34, { type: 'bandpass', f: 1200, slide: 6400, q: .8, vol: .26, attack: .03 }); tone(196, .3, { slide: -70, vol: .24 }); }
```

**`chant`** · ensemble · fixed pitch  
*Plays:* His Healing chant; Fallen Choirboy and priest-like hymns (some played low or high). Fixed pitch.  
*Original sound:* 1.36 s, level ×0.85  
- from 0 to 1.36 s: 12 quick bits of rough bright tone, each about 0.46 s, between 147 and 370 Hz, soft, swells in over 0.08 s, wobbling 5 times a second, dulled above 780 Hz, with echo
- from 0 to 1.36 s: 12 quick bits of pure tone, each about 0.46 s, between 147 and 371 Hz, soft, swells in over 0.08 s, wobbling 4 times a second

```js
chant: () => { [[0, [0, 7, 12]], [.3, [2, 9, 14]], [.6, [4, 7, 16]], [.9, [0, 7, 12]]].forEach(([d, c]) => c.forEach((n, i) => { const f = mtof(50 + n); tone(f, .46, { t: at(d), type: 'sawtooth', vib: 5, vol: .1 - i * .02, lp: 780, attack: .08, send: .4 }); tone(f * 1.004, .46, { t: at(d), vib: 4, vol: .1 - i * .02, attack: .08 }); })); }
```

**`faith`** · ensemble  
*Plays:* His dash charge behind the raised book.  
*Original sound:* 0.65 s  
- at 0 s: band of air noise (around) 420 Hz sweeping up to 3400, 0.3 s long, medium, swells in over 0.08 s
- at 0.05 s: pure tone 392 Hz sliding up to 400, 0.6 s long, soft, swells in over 0.04 s, wobbling 6 times a second, with echo
- at 0.05 s: pure tone 523 Hz sliding up to 533, 0.6 s long, faint, swells in over 0.04 s, wobbling 6 times a second, with echo
- at 0.05 s: pure tone 784 Hz sliding up to 800, 0.6 s long, faint, swells in over 0.04 s, wobbling 6 times a second, with echo
- at 0.06 s: pure tone 90 Hz sliding down to 50, 0.3 s long, medium

```js
faith: () => { noise(.3, { type: 'bandpass', f: 420, slide: 3400, q: 1, vol: .34, attack: .08 }); [392, 523, 784].forEach((f, i) => tone(f, .6, { t: at(.05), slide: f * .02, vib: 6, vol: .1 - i * .02, attack: .04, send: .35 })); tone(90, .3, { t: at(.06), slide: -40, vol: .34 }); }
```

**`heaven`** · ensemble · fixed pitch  
*Plays:* Holy Army Ultimate, angel moments, Fallen Deity scenes, victory. Fixed pitch.  
*Original sound:* 2.2 s, level ×1.55  
- at 0 s: rough bright tone 262 Hz, 0.3 s long, soft, dulled above 2300 Hz
- at 0 s: buzzy hollow tone 131 Hz, 0.3 s long, faint, dulled above 1200 Hz
- at 0 s: thin hiss (above) 5200 Hz, 1.4 s long, faint, swells in over 0.6 s
- at 0.16 s: rough bright tone 330 Hz, 0.3 s long, soft, dulled above 2300 Hz
- at 0.16 s: buzzy hollow tone 165 Hz, 0.3 s long, faint, dulled above 1200 Hz
- at 0.32 s: rough bright tone 392 Hz, 0.3 s long, soft, dulled above 2300 Hz
- at 0.32 s: buzzy hollow tone 196 Hz, 0.3 s long, faint, dulled above 1200 Hz
- at 0.5 s: rough bright tone 523 Hz, 1.1 s long, soft, dulled above 2300 Hz
- at 0.5 s: buzzy hollow tone 262 Hz, 1.1 s long, faint, dulled above 1200 Hz
- at 0.5 s: 5 pure tones together at 262 Hz, 330 Hz, 392 Hz, 523 Hz, 659 Hz, longest 1.7 s, faint, swells in over 0.3 s, wobbling 5 times a second, with echo

```js
heaven: () => { [[0, 60], [.16, 64], [.32, 67], [.5, 72]].forEach(([d, n]) => { const f = mtof(n); tone(f, d === .5 ? 1.1 : .3, { t: at(d), type: 'sawtooth', vol: .13, lp: 2300, attack: .025 }); tone(f / 2, d === .5 ? 1.1 : .3, { t: at(d), type: 'square', vol: .05, lp: 1200, attack: .025 }); }); [60, 64, 67, 72, 76].forEach((n, i) => tone(mtof(n), 1.7, { t: at(.5), vib: 5, vol: .06 - i * .006, attack: .3, send: .5 })); noise(1.4, { type: 'highpass', f: 5200, vol: .05, attack: .6 }); }
```

**`cryJerome`** · ensemble · fixed pitch  
*Plays:* His Ultimate. Fixed pitch.  
*Original sound:* 1.66 s, level ×1.9  
- a synthetic throat, normal adult (size 1), strong, breath mixed in 0.15, vibrato 5 Hz, a fifth above mixed in 0.3, echo 0.85. Syllables: at 0 s for 0.55 s "ah" 131→131 Hz; at 0.6 s for 0.9 s "eh-mm" 131→98 Hz.

```js
cryJerome: () => { voice([[0, .55, 131, 131, 'a'], [.6, .9, 131, 98, 'e', 'm']], { fifth: .3, vib: 5, vibd: 24, breath: .15, vol: .46, send: .85 }); }
```


## 10. Juno (ninja: kunai, shuriken, smoke)

**`kunai`** · ensemble  
*Plays:* Five of the six cuts of her combo, fast, at changing pitch. Very frequent.  
*Original sound:* 0.19 s, level ×3  
- at 0 s: band of air noise (around) 1700 Hz sweeping up to 7600, 0.12 s long, medium
- at 0.03 s: pure tone 4200 Hz, 0.16 s long, faint
- at 0.03 s: pure tone 6100 Hz, 0.14 s long, faint

```js
kunai: () => { noise(.12, { type: 'bandpass', f: 1700, slide: 7600, q: 1.5, vol: .34, attack: .02 }); ring([4200, 6100], .16, .02, { t: at(.03) }); }
```

**`kunaiBig`** · ensemble  
*Plays:* The last somersault slash and the spinning slash after a teleport.  
*Original sound:* 0.46 s, level ×1.6  
- at 0 s: band of air noise (around) 1100 Hz sweeping up to 7200, 0.24 s long, strong, swells in over 0.05 s
- at 0.06 s: thin hiss (above) 5600 Hz, 0.12 s long, soft
- at 0.06 s: pure tone 3500 Hz, 0.4 s long, faint
- at 0.06 s: pure tone 5200 Hz, 0.35 s long, faint
- at 0.06 s: pure tone 7000 Hz, 0.3 s long, faint

```js
kunaiBig: () => { noise(.24, { type: 'bandpass', f: 1100, slide: 7200, q: 1.3, vol: .4, attack: .05 }); noise(.12, { t: at(.06), type: 'highpass', f: 5600, vol: .13 }); ring([3500, 5200, 7000], .4, .03, { t: at(.06) }); }
```

**`starThrow`** · ensemble  
*Plays:* She throws shuriken (also Steel Ring perk, jester knives, butler cutlery).  
*Original sound:* 0.2 s, level ×3.2  
- at 0 s: narrow whistling air (around) 3600 Hz, 0.07 s long, medium
- at 0 s: pure tone 6200 Hz, 0.2 s long, faint
- at 0 s: pure tone 7900 Hz, 0.17 s long, faint
- at 0.04 s: narrow whistling air (around) 3100 Hz, 0.07 s long, soft
- at 0.09 s: narrow whistling air (around) 2600 Hz, 0.07 s long, soft

```js
starThrow: () => { for (let k = 0; k < 3; k++) noise(.07, { t: at(k * .045), type: 'bandpass', f: 3600 - k * 500, q: 3, vol: .26 - k * .06, attack: .02 }); ring([6200, 7900], .2, .016); }
```

**`kunaiThrow`** · ensemble  
*Plays:* Kunai Throw Special.  
*Original sound:* 0.36 s, level ×2.2  
- at 0 s: band of air noise (around) 700 Hz sweeping up to 5200, 0.2 s long, medium, swells in over 0.05 s
- at 0.06 s: pure tone 3900 Hz, 0.3 s long, faint
- at 0.06 s: pure tone 5600 Hz, 0.26 s long, faint

```js
kunaiThrow: () => { noise(.2, { type: 'bandpass', f: 700, slide: 5200, q: 1.6, vol: .38, attack: .05 }); ring([3900, 5600], .3, .022, { t: at(.06) }); }
```

**`kunaiLand`** · ensemble  
*Plays:* The kunai (or a shuriken) sticks into the ground.  
*Original sound:* 0.3 s, level ×4  
- at 0 s: muffled noise (below) 900 Hz, 0.03 s long, strong
- at 0 s: pure tone 1900 Hz, 0.3 s long, faint
- at 0 s: pure tone 3050 Hz, 0.26 s long, faint
- at 0 s: pure tone 4400 Hz, 0.22 s long, faint

```js
kunaiLand: () => { noise(.03, { type: 'lowpass', f: 900, vol: .6 }); ring([1900, 3050, 4400], .3, .03); }
```

**`kunaiGrab`** · ensemble  
*Plays:* She arrives and takes the kunai back.  
*Original sound:* 0.26 s, level ×4.5  
- at 0 s: band of air noise (around) 2600 Hz, 0.04 s long, medium
- at 0 s: pure tone 3400 Hz, 0.26 s long, faint
- at 0 s: pure tone 5100 Hz, 0.23 s long, faint

```js
kunaiGrab: () => { noise(.04, { type: 'bandpass', f: 2600, q: 2, vol: .3 }); ring([3400, 5100], .26, .034); }
```

**`blink`** · ensemble  
*Plays:* She flashes to her kunai.  
*Original sound:* 0.21 s, level ×2.5  
- at 0 s: band of air noise (around) 5200 Hz sweeping down to 500, 0.16 s long, medium
- at 0.09 s: band of air noise (around) 600 Hz sweeping up to 4200, 0.12 s long, medium, swells in over 0.05 s

```js
blink: () => { noise(.16, { type: 'bandpass', f: 5200, slide: 500, q: 1.2, vol: .36, attack: .01 }); noise(.12, { t: at(.09), type: 'bandpass', f: 600, slide: 4200, q: 1.4, vol: .3, attack: .05 }); }
```

**`blowdart`** · ensemble  
*Plays:* Blow dart Special.  
*Original sound:* 0.17 s, level ×2  
- at 0 s: band of air noise (around) 1500 Hz sweeping up to 4200, 0.09 s long, strong
- at 0 s: soft hollow tone 420 Hz sliding down to 190, 0.07 s long, medium
- at 0.05 s: thin hiss (above) 4600 Hz, 0.12 s long, soft

```js
blowdart: () => { noise(.09, { type: 'bandpass', f: 1500, slide: 4200, q: 1.3, vol: .6, attack: .008 }); tone(420, .07, { type: 'triangle', slide: -230, vol: .24 }); noise(.12, { t: at(.05), type: 'highpass', f: 4600, vol: .1 }); }
```

**`jutsu`** · ensemble · fixed pitch  
*Plays:* Vanish Ultimate: the hand signs. Fixed pitch.  
*Original sound:* 0.82 s, level ×2.2  
- at 0 s: band of air noise (around) 1500 Hz, 0.05 s long, medium
- at 0 s: soft hollow tone 294 Hz, 0.5 s long, faint, with echo
- at 0.16 s: band of air noise (around) 1500 Hz, 0.05 s long, medium
- at 0.16 s: soft hollow tone 349 Hz, 0.5 s long, faint, with echo
- at 0.3 s: band of air noise (around) 300 Hz sweeping up to 1600, 0.5 s long, soft, swells in over 0.35 s
- at 0.32 s: band of air noise (around) 1500 Hz, 0.05 s long, medium
- at 0.32 s: soft hollow tone 440 Hz, 0.5 s long, faint, with echo

```js
jutsu: () => { [0, .16, .32].forEach((d, i) => { noise(.05, { t: at(d), type: 'bandpass', f: 1500, q: 1.6, vol: .34 }); tone([294, 349, 440][i], .5, { t: at(d), vol: .07, type: 'triangle', send: .3 }); }); noise(.5, { t: at(.3), type: 'bandpass', f: 300, slide: 1600, q: 1, vol: .16, attack: .35 }); }
```

**`smoke`** · ensemble  
*Plays:* Smoke bombs: Murderer's blink, the Count's entrance.  
*Original sound:* 0.57 s, level ×1.7  
- at 0 s: muffled noise (below) 700 Hz, 0.12 s long, strong
- at 0.02 s: band of air noise (around) 1500 Hz sweeping down to 380, 0.55 s long, medium

```js
smoke: () => { noise(.12, { type: 'lowpass', f: 700, vol: .6 }); noise(.55, { t: at(.02), type: 'bandpass', f: 1500, slide: 380, q: .7, vol: .34, attack: .02 }); }
```

**`vanishAir`** · ensemble  
*Plays:* She disappears into smoke and reappears.  
*Before Codex:* this was not a separate sound. The game played `smoke` here, so it must sound the same as `smoke`.

**`dashcut`** · ensemble  
*Plays:* Her dash Passing cut.  
*Original sound:* 0.45 s, level ×1.6  
- at 0 s: band of air noise (around) 500 Hz sweeping up to 6800, 0.2 s long, strong, swells in over 0.08 s
- at 0.09 s: pure tone 3300 Hz, 0.36 s long, faint
- at 0.09 s: pure tone 4900 Hz, 0.31 s long, faint
- at 0.09 s: pure tone 6600 Hz, 0.27 s long, faint

```js
dashcut: () => { noise(.2, { type: 'bandpass', f: 500, slide: 6800, q: 1.2, vol: .42, attack: .08 }); ring([3300, 4900, 6600], .36, .03, { t: at(.09) }); }
```

**`cryJuno`** · ensemble · fixed pitch  
*Plays:* Her Ultimate. Fixed pitch.  
*Original sound:* 0.45 s, level ×1.7  
- a synthetic throat, small or high (size 1.22), strong, breath mixed in 1.1, echo 0.3. Syllables: at 0 s for 0.07 s "ee-ah" 330→420 Hz; at 0.09 s for 0.2 s "ah-uh" 430→300 Hz.

```js
cryJuno: () => voice([[0, .07, 330, 420, 'i', 'a', .9], [.09, .2, 430, 300, 'a', 'y']], { size: 1.22, breath: 1.1, vol: .4, send: .3 })
```


## 11. Jragon (demon: axe and fire)

**`axe`** · ensemble  
*Plays:* Axe swings 1 and 2; his fire spin.  
*Original sound:* 0.36 s, level ×1.76  
- at 0 s: band of air noise (around) 210 Hz sweeping up to 1250, 0.36 s long, strong, swells in over 0.13 s
- at 0 s: pure tone 68 Hz sliding up to 110, 0.34 s long, medium, swells in over 0.12 s

```js
axe: () => { noise(.36, { type: 'bandpass', f: 210, slide: 1250, q: .9, vol: .6, attack: .13 }); tone(68, .34, { slide: 42, vol: .22, attack: .12 }); }
```

**`axeBig`** · effects  
*Plays:* His third swing, the start of fire spin and Ultimate; giant bones thrown, armour's axe.  
*Original sound:* 0.6 s, level ×1.74  
- at 0 s: band of air noise (around) 160 Hz sweeping up to 1100, 0.46 s long, strong, swells in over 0.17 s
- at 0 s: pure tone 56 Hz sliding up to 96, 0.44 s long, medium, swells in over 0.15 s
- at 0.2 s: pure tone 880 Hz, 0.4 s long, faint
- at 0.2 s: pure tone 1370 Hz, 0.35 s long, faint
- at 0.2 s: pure tone 2210 Hz, 0.3 s long, faint

```js
axeBig: () => { noise(.46, { type: 'bandpass', f: 160, slide: 1100, q: .8, vol: .66, attack: .17 }); tone(56, .44, { slide: 40, vol: .28, attack: .15 }); ring([880, 1370, 2210], .4, .03, { t: at(.2) }); }
```

**`fireSmall`** · ensemble  
*Plays:* Fire catching: a Frighter set alight, enemy fire shot, candle and lantern flames. Perk cue for fire.  
*Original sound:* 0.3 s, level ×2.51  
- at 0 s: band of air noise (around) 650 Hz sweeping up to 2400, 0.3 s long, medium, swells in over 0.03 s
- at 0 s: rough bright tone 185 Hz sliding up to 325, 0.22 s long, soft, dulled above 900 Hz
- at 0 s: crackle of scattered sharp snaps 2600 Hz, 0.3 s long, strong

```js
fireSmall: () => { noise(.3, { type: 'bandpass', f: 650, slide: 2400, q: 1, vol: .32, attack: .03 }); tone(185, .22, { type: 'sawtooth', slide: 140, vol: .1, lp: 900 }); crackle(.3, .4, 2600); }
```

**`flames`** · ensemble  
*Plays:* Flames burning big: flame ring, flamethrower ticks, Lava Wave, Drake.  
*Original sound:* 0.55 s, level ×1.23  
- at 0 s: muffled noise (below) 1300 Hz sweeping down to 900, 0.55 s long, medium, swells in over 0.12 s
- at 0 s: deep brown rumble 260 Hz, 0.55 s long, strong, swells in over 0.1 s
- at 0 s: crackle of scattered sharp snaps 2400 Hz, 0.55 s long, strong, swells in over 0.1 s

```js
flames: () => { noise(.55, { f: 1300, slide: 900, vol: .3, attack: .12 }); rumble(.55, .4, 260, { attack: .1 }); crackle(.55, .7, 2400, { attack: .1 }); }
```

**`tide`** · ensemble  
*Plays:* Lava Wave rolling in; also every great wave of water or muck (Drowned Dreamer, Lurker, rain). Played lower or higher.  
*Original sound:* 2.6 s, level ×2.9  
- at 0 s: muffled noise (below) 300 Hz sweeping up to 1500, 2.6 s long, strong, swells in over 0.7 s
- at 0 s: pure tone 42 Hz sliding up to 56, 2.4 s long, strong, swells in over 0.5 s

```js
tide: () => { noise(2.6, { f: 300, slide: 1500, vol: .5, attack: .7 }); tone(42, 2.4, { slide: 14, vol: .4, attack: .5 }); }
```

**`cryJragon`** · ensemble · fixed pitch  
*Plays:* His Ultimate. Fixed pitch.  
*Original sound:* 1.08 s, level ×0.7  
- a synthetic throat, very large (size 0.64), strong, rattling growl at 26 Hz, breath mixed in 0.9, an octave below mixed in 0.5, overdriven 3.4, echo 0.3. Syllables: at 0 s for 0.22 s "oh-ah" 70→128 Hz; at 0.22 s for 0.7 s "ah-oh" 128→60 Hz.

```js
cryJragon: () => voice([[0, .22, 70, 128, 'o', 'a'], [.22, .7, 128, 60, 'a', 'o']], { size: .64, growl: 26, rattle: .8, sub: .5, breath: .9, drive: 3.4, jit: 60, vol: .66, send: .3 })
```

**`dragonWin`** · ensemble  
*Plays:* His victory pose, three times: fire puffs.  
*Before Codex:* this was not a separate sound. The game played `fireball` here, so it must sound the same as `fireball`.


## 12. Jracula (count: claws and bats)

**`talon`** · ensemble  
*Plays:* His claw swings; a crow's talons.  
*Original sound:* 0.16 s, level ×2.1  
- at 0 s: band of air noise (around) 1500 Hz sweeping up to 6400, 0.12 s long, medium
- at 0 s: band of air noise (around) 380 Hz sweeping up to 1100, 0.16 s long, soft, swells in over 0.03 s
- at 0.02 s: band of air noise (around) 2000 Hz sweeping up to 6400, 0.12 s long, medium
- at 0.04 s: band of air noise (around) 2500 Hz sweeping up to 6400, 0.12 s long, medium

```js
talon: () => { [0, .022, .044].forEach((d, i) => noise(.12, { t: at(d), type: 'bandpass', f: 1500 + i * 500, slide: 6400, q: 1.7, vol: .32, attack: .012 })); noise(.16, { type: 'bandpass', f: 380, slide: 1100, vol: .16, attack: .03 }); }
```

**`cloak`** · ensemble  
*Plays:* His cape: vanishing into bats, dash swoop, wing flaps; also vanishing tricks of others (Doll's box, decoys) and dark wings. Played very low for big wings.  
*Original sound:* 0.37 s, level ×2  
- at 0 s: band of air noise (around) 420 Hz sweeping up to 1700, 0.2 s long, medium, swells in over 0.05 s
- at 0.13 s: band of air noise (around) 1500 Hz sweeping down to 360, 0.24 s long, medium, swells in over 0.03 s

```js
cloak: () => { noise(.2, { type: 'bandpass', f: 420, slide: 1700, q: .9, vol: .36, attack: .05 }); noise(.24, { t: at(.13), type: 'bandpass', f: 1500, slide: 360, q: .8, vol: .3, attack: .03 }); }
```

**`squeak`** · ensemble  
*Plays:* He sends out a bat; bat skills. Perk-like.  
*Original sound:* 0.33 s, level ×2.4  
- at 0 s: soft hollow tone 2500 Hz sliding up to 3400, 0.06 s long, faint
- at 0 s: band of air noise (around) 700 Hz, 0.06 s long, medium
- at 0.07 s: soft hollow tone 2240 Hz sliding up to 3140, 0.06 s long, faint
- at 0.09 s: band of air noise (around) 700 Hz, 0.06 s long, medium
- at 0.15 s: soft hollow tone 1980 Hz sliding up to 2880, 0.06 s long, faint
- at 0.18 s: band of air noise (around) 700 Hz, 0.06 s long, medium
- at 0.27 s: band of air noise (around) 700 Hz, 0.06 s long, medium

```js
squeak: () => { [0, .07, .15].forEach((d, i) => tone(2500 - i * 260, .06, { t: at(d), slide: 900, vol: .09, type: 'triangle' })); [0, .09, .18, .27].forEach(d => noise(.06, { t: at(d), type: 'bandpass', f: 700, q: 1, vol: .22, attack: .02 })); }
```

**`bat`** · ensemble  
*Plays:* Bats flying in and attacking (his boss form and bat minions).  
*Original sound:* 0.22 s, level ×1.37  
- at 0 s: pure tone 2400 Hz sliding up to 3300, 0.12 s long, soft
- at 0.1 s: pure tone 2000 Hz sliding up to 3100, 0.12 s long, soft

```js
bat: () => { tone(2400, .12, { slide: 900, vol: .1 }); tone(2000, .12, { t: at(.1), slide: 1100, vol: .1 }); }
```

**`batswarm`** · ensemble  
*Plays:* Bat burst and Swarm Ultimate; the Count's entrance.  
*Original sound:* 0.85 s, level ×1.9  
- from 0 to 0.8 s: 14 quick bits of soft hollow tone, each about 0.07 s, between 1900 and 3070 Hz, faint
- from 0 to 0.85 s: 15 quick bits of band of air noise (around), each about 0.12 s, between 300 and 961 Hz, medium

```js
batswarm: () => { for (let k = 0; k < 14; k++) { tone(1900 + (k * 377) % 1300, .07, { t: at(k * .055 + (k % 3) * .012), slide: 800, vol: .055, type: 'triangle' }); noise(.07, { t: at(k * .06), type: 'bandpass', f: 520 + (k * 131) % 500, q: 1, vol: .2, attack: .02 }); } noise(.8, { type: 'bandpass', f: 300, slide: 1300, q: .8, vol: .26, attack: .2 }); }
```

**`nip`** · ensemble  
*Plays:* A bat bites and latches; drinking starts; small creatures nibbling.  
*Original sound:* 0.19 s, level ×3.1  
- at 0 s: band of air noise (around) 1900 Hz, 0.05 s long, strong
- at 0 s: pure tone 150 Hz sliding down to 80, 0.12 s long, soft
- at 0.03 s: band of air noise (around) 760 Hz sweeping down to 300, 0.16 s long, medium

```js
nip: () => { noise(.05, { type: 'bandpass', f: 1900, q: 1.4, vol: .4 }); noise(.16, { t: at(.03), type: 'bandpass', f: 760, slide: 300, q: 2, vol: .3 }); tone(150, .12, { slide: -70, vol: .2 }); }
```

**`grasp`** · ensemble  
*Plays:* He reaches out to drain blood.  
*Original sound:* 0.6 s, level ×0.85  
- at 0 s: rough bright tone 62 Hz sliding up to 132, 0.6 s long, soft, swells in over 0.1 s, wobbling 16 times a second, dulled above 520 Hz
- at 0 s: band of air noise (around) 380 Hz sweeping up to 1500, 0.55 s long, soft, swells in over 0.14 s

```js
grasp: () => { tone(62, .6, { type: 'sawtooth', slide: 70, vib: 16, vol: .2, lp: 520, attack: .1 }); noise(.55, { type: 'bandpass', f: 380, slide: 1500, q: 2.4, vol: .18, attack: .14 }); }
```

**`snatch`** · ensemble  
*Plays:* He catches a victim; a monkey snatches your goods; a hand seizes somebody.  
*Original sound:* 0.45 s, level ×2.1  
- at 0 s: rough bright tone 240 Hz sliding down to 70, 0.4 s long, soft, wobbling 24 times a second, dulled above 900 Hz
- at 0 s: band of air noise (around) 2400 Hz sweeping down to 420, 0.45 s long, medium

```js
snatch: () => { tone(240, .4, { type: 'sawtooth', slide: -170, vib: 24, vol: .16, lp: 900 }); noise(.45, { type: 'bandpass', f: 2400, slide: 420, q: 1.8, vol: .24, attack: .02 }); }
```

**`gulp`** · ensemble  
*Plays:* Drinking blood, drinking the dealer's potion, something being swallowed.  
*Original sound:* 0.19 s, level ×1.25  
- at 0 s: pure tone 130 Hz sliding up to 250, 0.11 s long, medium
- at 0 s: narrow whistling air (around) 520 Hz sweeping down to 240, 0.16 s long, medium
- at 0.09 s: pure tone 230 Hz sliding down to 120, 0.1 s long, medium

```js
gulp: () => { tone(130, .11, { slide: 120, vol: .3 }); tone(230, .1, { t: at(.09), slide: -110, vol: .24 }); noise(.16, { type: 'bandpass', f: 520, slide: 240, q: 3, vol: .3 }); }
```

**`cryJracula`** · ensemble · fixed pitch  
*Plays:* His Ultimate. Fixed pitch.  
*Original sound:* 0.9 s, level ×1.5  
- a synthetic throat, normal adult (size 0.95), strong, breath mixed in 0.5, overdriven 1.6, echo 0.6. Syllables: at 0 s for 0.12 s "ah-uh" 178→150 Hz; at 0.17 s for 0.12 s "ah-uh" 165→138 Hz; at 0.33 s for 0.12 s "ah-uh" 152→126 Hz; at 0.48 s for 0.12 s "ah-uh" 139→114 Hz; at 0.62 s for 0.12 s "ah-uh" 126→102 Hz.
- at 0 s: band of air noise (around) 5200 Hz sweeping down to 3200, 0.5 s long, soft, swells in over 0.2 s

```js
cryJracula: () => { voice([0, .17, .33, .48, .62].map((d, i) => [d, .12, 178 - i * 13, 150 - i * 12, 'a', 'y']), { size: .95, breath: .5, drive: 1.6, vol: .5, send: .6 }); noise(.5, { type: 'bandpass', f: 5200, slide: 3200, q: 1.2, vol: .12, attack: .2 }); }
```


## 13. Jacques (cursed captain: rapier and anchor)

**`rapier`** · ensemble  
*Plays:* First three rapier blows.  
*Original sound:* 0.22 s, level ×2.3  
- at 0 s: band of air noise (around) 2300 Hz sweeping up to 9000, 0.11 s long, medium
- at 0.02 s: pure tone 5100 Hz, 0.2 s long, faint
- at 0.02 s: pure tone 7300 Hz, 0.17 s long, faint

```js
rapier: () => { noise(.11, { type: 'bandpass', f: 2300, slide: 9000, q: 1.9, vol: .3, attack: .018 }); ring([5100, 7300], .2, .016, { t: at(.02) }); }
```

**`rapierBig`** · ensemble  
*Plays:* The final lunge and the hook's stab.  
*Original sound:* 0.48 s, level ×1.8  
- at 0 s: band of air noise (around) 1500 Hz sweeping up to 9200, 0.2 s long, medium, swells in over 0.05 s
- at 0.06 s: thin hiss (above) 6200 Hz, 0.1 s long, soft
- at 0.06 s: pure tone 4300 Hz, 0.42 s long, faint, with a little echo
- at 0.06 s: pure tone 6200 Hz, 0.37 s long, faint, with a little echo
- at 0.06 s: pure tone 8100 Hz, 0.31 s long, faint, with a little echo

```js
rapierBig: () => { noise(.2, { type: 'bandpass', f: 1500, slide: 9200, q: 1.6, vol: .36, attack: .05 }); noise(.1, { t: at(.06), type: 'highpass', f: 6200, vol: .1 }); ring([4300, 6200, 8100], .42, .024, { t: at(.06), send: .1 }); }
```

**`thrust`** · effects  
*Plays:* Dash lunge (Jacques), spear angels, spider legs, an angel companion.  
*Original sound:* 0.59 s, level ×1.39  
- at 0 s: band of air noise (around) 1300 Hz sweeping up to 8200, 0.26 s long, medium, swells in over 0.07 s
- at 0 s: pure tone 520 Hz sliding up to 1420, 0.2 s long, faint, swells in over 0.06 s
- at 0.09 s: pure tone 2480 Hz, 0.5 s long, faint, with a little echo
- at 0.09 s: pure tone 3710 Hz, 0.43 s long, faint, with a little echo
- at 0.09 s: pure tone 5230 Hz, 0.37 s long, faint, with a little echo

```js
thrust: () => { noise(.26, { type: 'bandpass', f: 1300, slide: 8200, q: 1.5, vol: .36, attack: .07 }); tone(520, .2, { slide: 900, vol: .06, attack: .06 }); ring([2480, 3710, 5230], .5, .04, { t: at(.09), send: .15 }); }
```

**`anchorGrab`** · ensemble  
*Plays:* He takes hold of the anchor or it comes back to his hand; scythes and shields caught by bosses. Perk cue.  
*Original sound:* 0.3 s, level ×3.6  
- at 0 s: soft hollow tone 520 Hz, 0.3 s long, faint
- at 0 s: soft hollow tone 830 Hz, 0.26 s long, faint
- at 0 s: soft hollow tone 1370 Hz, 0.22 s long, faint
- at 0 s: band of air noise (around) 800 Hz, 0.06 s long, medium

```js
anchorGrab: () => { ring([520, 830, 1370], .3, .05, { type: 'triangle' }); noise(.06, { type: 'bandpass', f: 800, q: 1.2, vol: .36 }); }
```

**`anchorThrow`** · ensemble  
*Plays:* Anchor thrown (ranged) and the Baron's shield throw.  
*Original sound:* 0.36 s, level ×1.2  
- from 0 to 0.36 s: 8 quick bits of band of air noise (around), each about 0.07 s, between 240 and 1840 Hz, strong, swells in over 0.1 s
- at 0 s: pure tone 76 Hz sliding up to 120, 0.3 s long, medium, swells in over 0.08 s

```js
anchorThrow: () => { noise(.36, { type: 'bandpass', f: 240, slide: 1250, q: 1, vol: .5, attack: .1 }); tone(76, .3, { slide: 44, vol: .26, attack: .08 }); for (let k = 0; k < 7; k++) noise(.03, { t: at(.08 + k * .042), type: 'bandpass', f: 1300 + k * 90, q: 2.2, vol: .1 }); }
```

**`anchorLand`** · ensemble  
*Plays:* Anchor crashing onto the ground.  
*Original sound:* 0.7 s, level ×1.3  
- at 0 s: 4 soft hollow tones together at 330 Hz, 540 Hz, 905 Hz, 1480 Hz, longest 0.7 s, faint, with a little echo
- at 0 s: muffled noise (below) 900 Hz sweeping down to 110, 0.2 s long, strong
- at 0 s: pure tone 62 Hz sliding down to 36, 0.3 s long, strong

```js
anchorLand: () => { ring([330, 540, 905, 1480], .7, .06, { type: 'triangle', send: .2 }); noise(.2, { f: 900, slide: 110, vol: .5 }); tone(62, .3, { slide: -26, vol: .5 }); }
```

**`ropePull`** · ensemble  
*Plays:* Rope hauled tight: anchor coming home, lasso reeling in, pulls by bandage or tongue. Perk cue.  
*Original sound:* 0.4 s, level ×3.6  
- from 0 to 0.35 s: 8 quick bits of band of air noise (around), each about 0.04 s, between 900 and 1740 Hz, soft
- at 0 s: rough bright tone 150 Hz sliding up to 270, 0.4 s long, faint, swells in over 0.05 s, dulled above 700 Hz

```js
ropePull: () => { for (let k = 0; k < 8; k++) noise(.035, { t: at(k * .045), type: 'bandpass', f: 900 + k * 120, slide: 1500 + k * 120, q: 2.4, vol: .2 }); tone(150, .4, { type: 'sawtooth', slide: 120, vol: .06, lp: 700, attack: .05 }); }
```

**`anchorSwing`** · ensemble  
*Plays:* Anchor Swing Special: once round in front.  
*Original sound:* 0.7 s, level ×1.1  
- at 0 s: band of air noise (around) 170 Hz sweeping up to 1500, 0.52 s long, strong, swells in over 0.2 s
- at 0 s: pure tone 58 Hz sliding up to 104, 0.5 s long, medium, swells in over 0.18 s
- at 0.2 s: soft hollow tone 610 Hz, 0.5 s long, faint
- at 0.2 s: soft hollow tone 980 Hz, 0.43 s long, faint

```js
anchorSwing: () => { noise(.52, { type: 'bandpass', f: 170, slide: 1500, q: .9, vol: .62, attack: .2 }); tone(58, .5, { slide: 46, vol: .3, attack: .18 }); ring([610, 980], .5, .02, { t: at(.2), type: 'triangle' }); }
```

**`anchorWake`** · ensemble  
*Plays:* Cursed Anchor Ultimate: the anchor rises by itself.  
*Original sound:* 1.5 s, level ×1.2  
- at 0 s: 4 soft hollow tones together at 196 Hz, 294 Hz, 466 Hz, 705 Hz, longest 1.5 s, soft, with echo
- at 0 s: pure tone 98 Hz sliding up to 150, 1.1 s long, strong, wobbling 6 times a second, with echo
- at 0 s: band of air noise (around) 500 Hz sweeping up to 1500, 0.9 s long, soft, with echo
- at 0.22 s: pure tone 1180 Hz, 0.7 s long, faint, with echo
- at 0.22 s: pure tone 1770 Hz, 0.61 s long, faint, with echo

```js
anchorWake: () => { ring([196, 294, 466, 705], 1.5, .11, { type: 'triangle', send: .5 }); tone(98, 1.1, { type: 'sine', slide: 52, vib: 6, vol: .4, send: .4 }); noise(.9, { type: 'bandpass', f: 500, slide: 1500, q: 2.4, vol: .2, send: .4 }); ring([1180, 1770], .7, .03, { t: at(.22), send: .5 }); }
```

**`kraken`** · ensemble  
*Plays:* The Kraken perk: tentacle arms grow from a Fighter's back (silent on Jacques himself).  
*Original sound:* 1.36 s  
- a synthetic throat, very large (size 0.52), strong, rattling growl at 17 Hz, breath mixed in 0.9, an octave below mixed in 0.6, overdriven 3, echo 0.5. Syllables: at 0 s for 0.5 s "oo-oh" 52→84 Hz; at 0.5 s for 0.7 s "oh-oo" 84→40 Hz.
- at 0 s: band of air noise (around) 420 Hz sweeping up to 1300, 0.7 s long, medium, swells in over 0.05 s
- from 0.03 to 0.5 s: 8 quick bits of muffled noise (below), each about 0.12 s, between 900 and 900 Hz, medium
- from 0.03 to 0.54 s: 8 quick bits of pure tone, each about 0.16 s, between 170 and 310 Hz, soft, wobbling 17 times a second

```js
kraken: () => { voice([[0, .5, 52, 84, 'u', 'o'], [.5, .7, 84, 40, 'o', 'u']], { size: .52, growl: 17, rattle: .9, sub: .6, breath: .9, drive: 3, jit: 80, wide: 26, vol: .62, send: .5 }); for (let k = 0; k < 8; k++) { noise(.12, { t: at(.03 + k * .05), f: 900, slide: 170, q: 5, vol: .26 }); tone(170 + 20 * k, .16, { t: at(.03 + k * .05), slide: -90, vib: 17, vol: .12 }); } noise(.7, { type: 'bandpass', f: 420, slide: 1300, q: 1.6, vol: .3, attack: .05 }); }
```

**`lash`** · ensemble  
*Plays:* A tentacle whipping out; the Brute and Horror striking.  
*Original sound:* 0.28 s, level ×2.6  
- at 0 s: band of air noise (around) 600 Hz sweeping up to 2400, 0.17 s long, medium, swells in over 0.05 s
- at 0.12 s: pure tone 150 Hz sliding down to 70, 0.16 s long, medium, wobbling 15 times a second
- at 0.13 s: muffled noise (below) 1000 Hz sweeping down to 200, 0.09 s long, strong

```js
lash: () => { noise(.17, { type: 'bandpass', f: 600, slide: 2400, q: 1.6, vol: .34, attack: .05 }); noise(.09, { t: at(.13), f: 1000, slide: 200, q: 4, vol: .4 }); tone(150, .16, { t: at(.12), slide: -80, vib: 15, vol: .24 }); }
```

**`cryJacques`** · ensemble · fixed pitch  
*Plays:* His Ultimate. Fixed pitch.  
*Original sound:* 1.42 s, level ×0.62  
- a synthetic throat, large (size 0.84), strong, rattling growl at 24 Hz, breath mixed in 0.6, an octave below mixed in 0.35, overdriven 2.4, echo 0.35. Syllables: at 0 s for 0.3 s "ah-uh" 96→118 Hz; at 0.3 s for 0.22 s "oh" 118→92 Hz; at 0.56 s for 0.7 s "ah-oh" 128→58 Hz.

```js
cryJacques: () => voice([[0, .3, 96, 118, 'a', 'y'], [.3, .22, 118, 92, 'o'], [.56, .7, 128, 58, 'a', 'o']], { size: .84, growl: 24, rattle: .55, sub: .35, breath: .6, drive: 2.4, jit: 40, vol: .58, send: .35 })
```


## 14. Jasper (mad scientist)

**`clip`** · ensemble  
*Plays:* His three clipboard swings.  
*Original sound:* 0.12 s, level ×2.5  
- at 0 s: band of air noise (around) 620 Hz sweeping up to 2100, 0.12 s long, medium, swells in over 0.03 s
- at 0.05 s: thin hiss (above) 3800 Hz, 0.05 s long, faint

```js
clip: () => { noise(.12, { type: 'bandpass', f: 620, slide: 2100, q: 1.1, vol: .3, attack: .03 }); noise(.05, { t: at(.05), type: 'highpass', f: 3800, vol: .08 }); }
```

**`labThrow`** · ensemble  
*Plays:* He throws lab equipment (and many flasks in his Ultimate).  
*Original sound:* 0.17 s, level ×2.6  
- at 0 s: band of air noise (around) 480 Hz sweeping up to 1900, 0.17 s long, medium, swells in over 0.04 s

```js
labThrow: () => { noise(.17, { type: 'bandpass', f: 480, slide: 1900, q: 1.1, vol: .34, attack: .04 }); }
```

**`fuse`** · ensemble  
*Plays:* The explosive beaker is lit; a bloated corpse about to burst.  
*Original sound:* 0.36 s, level ×1.5  
- at 0 s: crackle of scattered sharp snaps 4200 Hz, 0.36 s long, strong
- at 0 s: band of air noise (around) 1800 Hz sweeping up to 5200, 0.36 s long, soft, swells in over 0.06 s
- from 0.03 to 0.33 s: 6 quick bits of pure tone, each about 0.05 s, between 300 and 750 Hz, faint

```js
fuse: () => { crackle(.36, .7, 4200, { q: .5, attack: .02 }); noise(.36, { type: 'bandpass', f: 1800, slide: 5200, q: 1.4, vol: .16, attack: .06 }); for (let k = 0; k < 6; k++) tone(300 + 90 * k, .05, { t: at(.03 + k * .05), slide: 120, vol: .08 }); }
```

**`shatter`** · ensemble  
*Plays:* A flask or any glass or stone shell breaking. Perk cue.  
*Original sound:* 0.34 s, level ×1.7  
- at 0 s: thin hiss (above) 3800 Hz, 0.05 s long, strong
- from 0 to 0.34 s: 10 quick bits of pure tone, each about 0.15 s, between 3100 and 6560 Hz, faint
- at 0.02 s: thin hiss (above) 6200 Hz, 0.22 s long, soft

```js
shatter: () => { noise(.05, { type: 'highpass', f: 3800, vol: .5 }); [0, .03, .07, .12, .18].forEach((d, i) => ring([3100 + 620 * ((i * 3) % 5), 5200 + 340 * i], .16, .036, { t: at(d), type: 'sine' })); noise(.22, { t: at(.02), type: 'highpass', f: 6200, vol: .16 }); }
```

**`gas`** · ensemble  
*Plays:* A poison cloud puffing out (flask, doll, witch, acid). Perk cue.  
*Original sound:* 0.7 s, level ×2.5  
- at 0 s: band of air noise (around) 2600 Hz sweeping down to 900, 0.7 s long, medium, swells in over 0.03 s
- from 0.04 to 0.54 s: 7 quick bits of pure tone, each about 0.08 s, between 180 and 480 Hz, soft

```js
gas: () => { noise(.7, { type: 'bandpass', f: 2600, slide: 900, q: .8, vol: .24, attack: .03 }); for (let k = 0; k < 7; k++) tone(180 + 50 * ((k * 5) % 7), .08, { t: at(.04 + k * .07), slide: 150, vol: .1 }); }
```

**`cough`** · ensemble  
*Plays:* Somebody poisoned coughing; a bad potion.  
*Note:* the Old button plays `gas` here, because the code was changed since. The original is the recipe below.  
*Original sound:* 0.52 s, level ×1.5  
- a synthetic throat, normal adult (size 1.05), strong, rattling growl at 33 Hz, breath mixed in 3, echo 0.1. Syllables: at 0 s for 0.11 s "uh-ah" 190→130 Hz; at 0.2 s for 0.16 s "ah-uh" 180→104 Hz.
- at 0 s: band of air noise (around) 1500 Hz, 0.1 s long, soft

```js
cough: () => { voice([[0, .11, 190, 130, 'y', 'a', .9], [.2, .16, 180, 104, 'a', 'y']], { size: 1.05, breath: 3, growl: 33, rattle: .6, vol: .4, send: .1 }); noise(.1, { type: 'bandpass', f: 1500, q: 1, vol: .16 }); }
```

**`iceburst`** · ensemble  
*Plays:* A freezing flask bursting.  
*Original sound:* 0.7 s, level ×1.8  
- at 0 s: thin hiss (above) 4600 Hz, 0.08 s long, strong
- at 0 s: 4 pure tones together at 1960 Hz, 2620 Hz, 3520 Hz, 4700 Hz, longest 0.7 s, faint, with echo
- at 0 s: band of air noise (around) 5200 Hz sweeping down to 1500, 0.5 s long, soft

```js
iceburst: () => { noise(.08, { type: 'highpass', f: 4600, vol: .4 }); ring([1960, 2620, 3520, 4700], .7, .05, { type: 'sine', send: .3 }); noise(.5, { type: 'bandpass', f: 5200, slide: 1500, q: 1, vol: .18, attack: .01 }); }
```

**`cryJasper`** · ensemble · fixed pitch  
*Plays:* His Ultimate. Fixed pitch.  
*Original sound:* 1.04 s, level ×0.75  
- a synthetic throat, normal adult (size 1.1), strong, rattling growl at 33 Hz, breath mixed in 0.7, overdriven 1.8, echo 0.3. Syllables: at 0 s for 0.08 s "eh-oo" 230→300 Hz; at 0.1 s for 0.24 s "oo-ee" 300→380 Hz; at 0.38 s for 0.5 s "ah" 390→210 Hz. Plus 1 short s/k noises.

```js
cryJasper: () => voice([[0, .08, 230, 300, 'e', 'u', .8], [.1, .24, 300, 380, 'u', 'i'], [.38, .5, 390, 210, 'a', 'a']], { size: 1.1, breath: .7, growl: 33, rattle: .35, drive: 1.8, jit: 30, vol: .48, send: .3, hiss: [[0, .04, 3800, .2]] })
```


## 15. Jackson (farmer: hoe, lasso, horse)

**`hoe`** · ensemble  
*Plays:* Three of the four hoe blows.  
*Original sound:* 0.21 s, level ×2.4  
- at 0 s: band of air noise (around) 420 Hz sweeping up to 1900, 0.15 s long, strong, swells in over 0.04 s
- at 0.05 s: pure tone 2100 Hz, 0.16 s long, faint
- at 0.05 s: pure tone 3300 Hz, 0.14 s long, faint

```js
hoe: () => { noise(.15, { type: 'bandpass', f: 420, slide: 1900, q: 1.1, vol: .42, attack: .045 }); ring([2100, 3300], .16, .014, { t: at(.05) }); }
```

**`hoeBig`** · ensemble  
*Plays:* The fourth blow and his dash charge.  
*Original sound:* 0.39 s, level ×1.3  
- at 0 s: band of air noise (around) 280 Hz sweeping up to 1700, 0.26 s long, strong, swells in over 0.1 s
- at 0 s: pure tone 80 Hz sliding up to 110, 0.22 s long, soft, swells in over 0.07 s
- at 0.09 s: pure tone 1800 Hz, 0.3 s long, faint
- at 0.09 s: pure tone 2900 Hz, 0.26 s long, faint

```js
hoeBig: () => { noise(.26, { type: 'bandpass', f: 280, slide: 1700, q: 1, vol: .52, attack: .1 }); ring([1800, 2900], .3, .02, { t: at(.09) }); tone(80, .22, { slide: 30, vol: .16, attack: .07 }); }
```

**`snap`** · ensemble  
*Plays:* Lasso lashes 1 and 2.  
*Original sound:* 0.2 s, level ×2  
- at 0 s: band of air noise (around) 900 Hz sweeping up to 5200, 0.1 s long, medium, swells in over 0.05 s
- at 0.07 s: thin hiss (above) 2400 Hz, 0.04 s long, strong
- at 0.08 s: band of air noise (around) 1900 Hz sweeping down to 700, 0.12 s long, soft, with a little echo

```js
snap: () => { noise(.1, { type: 'bandpass', f: 900, slide: 5200, q: 1.6, vol: .26, attack: .05 }); noise(.035, { t: at(.075), type: 'highpass', f: 2400, vol: .6 }); noise(.12, { t: at(.08), type: 'bandpass', f: 1900, slide: 700, q: .9, vol: .2, send: .2 }); }
```

**`snapBig`** · ensemble  
*Plays:* Last lash, loop thrown, roots or doll arms snapping.  
*Original sound:* 0.35 s, level ×1.5  
- at 0 s: band of air noise (around) 520 Hz sweeping up to 5200, 0.15 s long, medium, swells in over 0.09 s
- at 0.12 s: thin hiss (above) 1800 Hz, 0.04 s long, strong
- at 0.12 s: soft hollow tone 210 Hz sliding down to 90, 0.07 s long, medium
- at 0.13 s: band of air noise (around) 1700 Hz sweeping down to 500, 0.22 s long, medium, with echo

```js
snapBig: () => { noise(.15, { type: 'bandpass', f: 520, slide: 5200, q: 1.4, vol: .34, attack: .09 }); noise(.045, { t: at(.12), type: 'highpass', f: 1800, vol: .8 }); tone(210, .07, { t: at(.12), type: 'triangle', slide: -120, vol: .24 }); noise(.22, { t: at(.13), type: 'bandpass', f: 1700, slide: 500, q: .8, vol: .24, send: .35 }); }
```

**`ropeWhirl`** · ensemble  
*Plays:* The lasso spinning overhead before lashing or catching.  
*Original sound:* 0.41 s, level ×2.8  
- at 0 s: band of air noise (around) 380 Hz sweeping up to 1250, 0.15 s long, medium, swells in over 0.06 s
- at 0.13 s: band of air noise (around) 440 Hz sweeping up to 1250, 0.15 s long, medium, swells in over 0.06 s
- at 0.26 s: band of air noise (around) 500 Hz sweeping up to 1250, 0.15 s long, medium, swells in over 0.06 s

```js
ropeWhirl: () => { [0, .13, .26].forEach((d, i) => noise(.15, { t: at(d), type: 'bandpass', f: 380 + 60 * i, slide: 1250, q: 1.3, vol: .32, attack: .06 })); }
```

**`whistle`** · ensemble · fixed pitch  
*Plays:* He whistles for his horse (Ultimate). Fixed pitch.  
*Original sound:* 0.5 s, level ×2.1  
- at 0 s: pure tone 1500 Hz sliding up to 2400, 0.16 s long, soft, wobbling 9 times a second, with echo
- at 0 s: pure tone 3000 Hz sliding up to 4800, 0.16 s long, faint
- at 0 s: narrow whistling air (around) 1500 Hz sweeping up to 2400, 0.16 s long, soft
- at 0.2 s: pure tone 2500 Hz sliding down to 1400, 0.3 s long, soft, wobbling 9 times a second, with echo
- at 0.2 s: pure tone 5000 Hz sliding down to 2800, 0.3 s long, faint
- at 0.2 s: narrow whistling air (around) 2500 Hz sweeping down to 1400, 0.3 s long, soft

```js
whistle: () => { for (const [d, f, s, l] of [[0, 1500, 900, .16], [.2, 2500, -1100, .3]]) { tone(f, l, { t: at(d), slide: s, vol: .2, attack: .02, vib: 9, send: .4 }); tone(f * 2, l, { t: at(d), slide: s * 2, vol: .03, attack: .02 }); noise(l, { t: at(d), type: 'bandpass', f, slide: f + s, q: 7, vol: .2, attack: .02 }); } }
```

**`neigh`** · ensemble · fixed pitch  
*Plays:* The horse arrives and rears. Fixed pitch (played lower in his other look).  
*Original sound:* 1.25 s, level ×1.6  
- a synthetic throat, normal adult (size 1.05), strong, rattling growl at 23 Hz, breath mixed in 1.1, vibrato 13 Hz, echo 0.35. Syllables: at 0 s for 0.12 s "ee" 520→900 Hz; at 0.12 s for 0.16 s "ee-eh" 900→780 Hz; at 0.28 s for 0.16 s "eh-ee" 790→640 Hz; at 0.44 s for 0.18 s "eh-ah" 650→480 Hz; at 0.62 s for 0.34 s "ah-oo" 480→250 Hz.
- at 0.95 s: band of air noise (around) 700 Hz sweeping down to 300, 0.3 s long, medium, swells in over 0.04 s

```js
neigh: () => { voice([[0, .12, 520, 900, 'i', 'i', .8], [.12, .16, 900, 780, 'i', 'e'], [.28, .16, 790, 640, 'e', 'i'], [.44, .18, 650, 480, 'e', 'a'], [.62, .34, 480, 250, 'a', 'u']], { size: 1.05, growl: 23, rattle: .85, breath: 1.1, jit: 60, vib: 13, vibd: 90, vol: .46, send: .35 }); noise(.3, { t: at(.95), type: 'bandpass', f: 700, slide: 300, q: 1.2, vol: .22, attack: .04 }); }
```

**`hoof`** · ensemble  
*Plays:* Every hoof beat while riding, the walk on the map, beast charges.  
*Original sound:* 0.15 s, level ×1.3  
- at 0 s: pure tone 120 Hz sliding down to 70, 0.07 s long, strong
- at 0 s: band of air noise (around) 900 Hz, 0.04 s long, medium
- at 0.07 s: pure tone 100 Hz sliding down to 60, 0.07 s long, medium
- at 0.07 s: band of air noise (around) 760 Hz, 0.04 s long, medium

```js
hoof: () => { tone(120, .07, { slide: -50, vol: .4 }); noise(.04, { type: 'bandpass', f: 900, q: 1.6, vol: .36 }); tone(100, .07, { t: at(.075), slide: -40, vol: .3 }); noise(.035, { t: at(.075), type: 'bandpass', f: 760, q: 1.6, vol: .28 }); }
```

**`poof`** · ensemble  
*Plays:* The horse appears or leaves.  
*Original sound:* 0.5 s, level ×1.8  
- at 0 s: band of air noise (around) 1300 Hz sweeping down to 260, 0.34 s long, strong
- at 0 s: muffled noise (below) 520 Hz sweeping down to 120, 0.5 s long, medium, swells in over 0.03 s
- at 0 s: pure tone 130 Hz sliding down to 70, 0.16 s long, soft

```js
poof: () => { noise(.34, { type: 'bandpass', f: 1300, slide: 260, q: .7, vol: .42, attack: .015 }); noise(.5, { f: 520, slide: 120, vol: .3, attack: .03 }); tone(130, .16, { slide: -60, vol: .2 }); }
```

**`cryJackson`** · ensemble · fixed pitch  
*Plays:* His Ultimate. Fixed pitch.  
*Original sound:* 1.23 s  
- a synthetic throat, normal adult (size 0.98), strong, rattling growl at 21 Hz, breath mixed in 0.4, overdriven 2, echo 0.4. Syllables: at 0 s for 0.1 s "ee" 170→210 Hz; at 0.1 s for 0.5 s "ee-ah" 220→260 Hz; at 0.62 s for 0.45 s "ah" 250→140 Hz.

```js
cryJackson: () => voice([[0, .1, 170, 210, 'i', 'i', .8], [.1, .5, 220, 260, 'i', 'a'], [.62, .45, 250, 140, 'a', 'a']], { size: .98, breath: .4, growl: 21, rattle: .25, drive: 2, jit: 26, vol: .5, send: .4 })
```


## 16. Jupiter (god of lightning)

**`volt`** · ensemble  
*Plays:* Thunder fists blows 1 and 2; electric dash.  
*Original sound:* 0.2 s, level ×1.5  
- at 0 s: band of air noise (around) 330 Hz sweeping up to 1300, 0.17 s long, medium, swells in over 0.04 s
- at 0 s: crackle of scattered sharp snaps 3600 Hz, 0.2 s long, strong
- at 0 s: buzzy hollow tone 140 Hz sliding up to 270, 0.14 s long, faint, wobbling 55 times a second, dulled above 2600 Hz

```js
volt: () => { noise(.17, { type: 'bandpass', f: 330, slide: 1300, q: 1, vol: .3, attack: .04 }); crackle(.2, .9, 3600, { q: .5 }); tone(140, .14, { type: 'square', slide: 130, vib: 55, vol: .07, lp: 2600 }); }
```

**`voltBig`** · ensemble  
*Plays:* The third, paralysing blow.  
*Original sound:* 0.36 s, level ×1.1  
- at 0 s: band of air noise (around) 260 Hz sweeping up to 1500, 0.3 s long, strong, swells in over 0.1 s
- at 0 s: crackle of scattered sharp snaps 3100 Hz, 0.36 s long, strong
- at 0 s: buzzy hollow tone 96 Hz sliding up to 216, 0.3 s long, soft, wobbling 50 times a second, dulled above 2200 Hz

```js
voltBig: () => { noise(.3, { type: 'bandpass', f: 260, slide: 1500, q: .9, vol: .42, attack: .1 }); crackle(.36, 1.2, 3100, { q: .4 }); tone(96, .3, { type: 'square', slide: 120, vib: 50, vol: .1, lp: 2200 }); }
```

**`voltHit`** · ensemble  
*Plays:* His fists hitting; Tesla Zombie's shock; anyone being numbed.  
*Original sound:* 0.16 s, level ×2.5  
- at 0 s: muffled noise (below) 1500 Hz sweeping down to 280, 0.07 s long, strong
- at 0 s: soft hollow tone 112 Hz sliding down to 54, 0.16 s long, strong
- at 0 s: crackle of scattered sharp snaps 3800 Hz, 0.16 s long, strong

```js
voltHit: () => { noise(.07, { f: 1500, slide: 280, vol: .42 }); tone(112, .16, { type: 'triangle', slide: -58, vol: .4 }); crackle(.16, 1, 3800, { q: .5 }); }
```

**`electricDash`** · ensemble  
*Plays:* His dash; other electric dashes and the EMP.  
*Original sound:* 0.36 s, level ×1.64  
- at 0 s: band of air noise (around) 700 Hz sweeping up to 6200, 0.3 s long, medium
- at 0 s: crackle of scattered sharp snaps 3900 Hz, 0.36 s long, strong
- at 0 s: buzzy hollow tone 160 Hz sliding up to 420, 0.24 s long, soft, wobbling 60 times a second, dulled above 3200 Hz

```js
electricDash: () => { noise(.3, { type: 'bandpass', f: 700, slide: 6200, q: 1, vol: .28 }); crackle(.36, 1.2, 3900, { q: .4 }); tone(160, .24, { type: 'square', slide: 260, vib: 60, vol: .12, lp: 3200 }); }
```

**`joltcast`** · ensemble  
*Plays:* Lightning bolt fired.  
*Original sound:* 0.4 s, level ×2.1  
- at 0 s: crackle of scattered sharp snaps 3200 Hz, 0.4 s long, strong
- at 0 s: band of air noise (around) 500 Hz sweeping up to 5200, 0.32 s long, medium, swells in over 0.03 s
- at 0 s: rough bright tone 190 Hz sliding up to 610, 0.3 s long, soft, wobbling 48 times a second, dulled above 2800 Hz

```js
joltcast: () => { crackle(.4, 1.1, 3200, { q: .4 }); noise(.32, { type: 'bandpass', f: 500, slide: 5200, q: 1, vol: .34, attack: .03 }); tone(190, .3, { type: 'sawtooth', slide: 420, vib: 48, vol: .13, lp: 2800 }); }
```

**`joltHit`** · ensemble  
*Plays:* Lightning bolt or storm striking somebody.  
*Original sound:* 0.36 s, level ×1.45  
- at 0 s: thin hiss (above) 1700 Hz, 0.06 s long, strong
- at 0 s: crackle of scattered sharp snaps 2900 Hz, 0.36 s long, strong
- at 0 s: pure tone 84 Hz sliding down to 44, 0.34 s long, strong
- at 0 s: muffled noise (below) 1700 Hz sweeping down to 120, 0.36 s long, medium

```js
joltHit: () => { noise(.06, { type: 'highpass', f: 1700, vol: .42 }); crackle(.36, 1.3, 2900, { q: .4 }); tone(84, .34, { slide: -40, vol: .46 }); noise(.36, { f: 1700, slide: 120, vol: .28 }); }
```

**`boltcharge`** · ensemble  
*Plays:* Lightning building up: before Thunderstrike and beam, a Tesla charging, the Fallen Deity aiming.  
*Original sound:* 1.11 s, level ×1.7  
- from 0 to 1.11 s: 9 quick bits of crackle of scattered sharp snaps, each about 0.14 s, between 1900 and 4540 Hz, strong
- at 0 s: rough bright tone 62 Hz sliding up to 136, 1.1 s long, soft, swells in over 0.5 s, wobbling 31 times a second, dulled above 700 Hz
- at 0 s: rough bright tone 310 Hz sliding up to 870, 1.1 s long, faint, swells in over 0.7 s, wobbling 24 times a second, dulled above 2600 Hz

```js
boltcharge: () => { for (let k = 0; k < 9; k++) crackle(.09 + k * .012, .14 + k * .035, 1900 + k * 330, { t: at(k * .115) }); tone(62, 1.1, { type: 'sawtooth', slide: 74, vib: 31, vol: .16, lp: 700, attack: .5 }); tone(310, 1.1, { type: 'sawtooth', slide: 560, vib: 24, vol: .045, lp: 2600, attack: .7 }); }
```

**`joltstrike`** · ensemble  
*Plays:* Thunderstrike and the Wrath of Heaven strikes.  
*Original sound:* 0.8 s, level ×1.2  
- at 0 s: thin hiss (above) 1500 Hz, 0.07 s long, strong
- at 0 s: crackle of scattered sharp snaps 3300 Hz, 0.34 s long, strong
- at 0 s: muffled noise (below) 2100 Hz sweeping down to 90, 0.7 s long, medium
- at 0 s: deep brown rumble 230 Hz, 0.8 s long, strong
- at 0 s: pure tone 70 Hz sliding down to 36, 0.5 s long, medium

```js
joltstrike: () => { noise(.07, { type: 'highpass', f: 1500, vol: .46 }); crackle(.34, 1.2, 3300, { q: .4 }); noise(.7, { f: 2100, slide: 90, vol: .36, attack: .012 }); rumble(.8, .6, 230, { attack: .02 }); tone(70, .5, { slide: -34, vol: .34 }); }
```

**`joltbeam`** · ensemble  
*Plays:* Lightning beam.  
*Original sound:* 0.8 s  
- at 0 s: crackle of scattered sharp snaps 3000 Hz, 0.75 s long, strong
- at 0 s: rough bright tone 147 Hz, 0.6 s long, soft, wobbling 41 times a second, dulled above 2700 Hz
- at 0 s: rough bright tone 221 Hz, 0.6 s long, soft, wobbling 41 times a second, dulled above 2700 Hz
- at 0 s: rough bright tone 294 Hz, 0.6 s long, soft, wobbling 41 times a second, dulled above 2700 Hz
- at 0 s: band of air noise (around) 2100 Hz sweeping down to 900, 0.7 s long, medium
- at 0 s: pure tone 58 Hz sliding down to 36, 0.7 s long, strong
- at 0 s: deep brown rumble 240 Hz, 0.8 s long, strong

```js
joltbeam: () => { crackle(.75, 1.4, 3000, { q: .35 }); [147, 221, 294].forEach(f => tone(f, .6, { type: 'sawtooth', vib: 41, vol: .1, lp: 2700, attack: .01 })); noise(.7, { type: 'bandpass', f: 2100, slide: 900, q: .9, vol: .3 }); tone(58, .7, { slide: -22, vol: .5 }); rumble(.8, .6, 240); }
```

**`thunder`** · ensemble  
*Plays:* Jupiter's Ultimate starts; boss entrances; lightning over the title screen.  
*Original sound:* 2.6 s, level ×2.85  
- at 0 s: muffled noise (below) 2600 Hz sweeping down to 400, 0.25 s long, medium
- at 0 s: muffled noise (below) 420 Hz sweeping down to 50, 2.6 s long, strong, swells in over 0.05 s
- at 0 s: pure tone 48 Hz sliding down to 28, 2.2 s long, strong, swells in over 0.1 s

```js
thunder: () => { noise(.25, { f: 2600, slide: 400, vol: .3 }); noise(2.6, { f: 420, slide: 50, vol: .55, attack: .05 }); tone(48, 2.2, { slide: -20, vol: .4, attack: .1 }); }
```

**`strike`** · ensemble  
*Plays:* A lightning bolt from the sky (the Deity's smite, the laboratory entrance).  
*Original sound:* 1.4 s, level ×1.29  
- at 0 s: thin hiss (above) 1300 Hz, 0.09 s long, strong
- at 0 s: crackle of scattered sharp snaps 3000 Hz, 0.4 s long, strong
- at 0 s: muffled noise (below) 2300 Hz sweeping down to 80, 1.1 s long, strong
- at 0 s: deep brown rumble 240 Hz, 1.4 s long, strong, swells in over 0.03 s
- at 0 s: pure tone 62 Hz sliding down to 30, 0.9 s long, strong

```js
strike: () => { noise(.09, { type: 'highpass', f: 1300, vol: .5 }); crackle(.4, 1.2, 3000, { q: .4 }); noise(1.1, { f: 2300, slide: 80, vol: .42, attack: .02 }); rumble(1.4, .9, 240, { attack: .03 }); tone(62, .9, { slide: -32, vol: .4 }); }
```

**`zap`** · ensemble  
*Plays:* Electric sparks: chain lightning, floor discharge, perks. Perk cue.  
*Original sound:* 0.34 s, level ×1.4  
- at 0 s: crackle of scattered sharp snaps 3400 Hz, 0.34 s long, strong
- at 0 s: buzzy hollow tone 118 Hz, 0.26 s long, soft, wobbling 58 times a second, dulled above 2600 Hz
- at 0 s: rough bright tone 1900 Hz sliding down to 400, 0.12 s long, faint, dulled above 5000 Hz

```js
zap: () => { crackle(.34, 1.1, 3400, { q: .4 }); tone(118, .26, { type: 'square', vib: 58, vol: .13, lp: 2600 }); tone(1900, .12, { type: 'sawtooth', slide: -1500, vol: .08, lp: 5000 }); }
```

**`cryJupiter`** · ensemble · fixed pitch  
*Plays:* His Ultimate. Fixed pitch.  
*Original sound:* 1.23 s  
- a synthetic throat, large (size 0.8), strong, rattling growl at 20 Hz, breath mixed in 0.2, an octave below mixed in 0.35, a fifth above mixed in 0.15, overdriven 2.2, echo 0.7. Syllables: at 0 s for 0.2 s "ah-ee" 116→140 Hz; at 0.22 s for 0.85 s "oh-ah" 148→84 Hz.
- at 0 s: deep brown rumble 170 Hz, 1.1 s long, strong, swells in over 0.05 s

```js
cryJupiter: () => { voice([[0, .2, 116, 140, 'a', 'i'], [.22, .85, 148, 84, 'o', 'a']], { size: .8, sub: .35, fifth: .15, growl: 20, rattle: .2, drive: 2.2, breath: .2, vol: .62, send: .7, wide: 14 }); rumble(1.1, .5, 170, { attack: .05 }); }
```


## 17. Boss voices (spoken lines in speech bubbles)

**`sayHulk`** · effects · fixed pitch  
*Plays:* The Grave Giant: "BRAINS!!!!"  
*Original sound:* 1.85 s, level ×1.3  
- a synthetic throat, large (size 0.8), strong, rattling growl at 31 Hz, breath mixed in 0.5, an octave below mixed in 0.45, overdriven 3.4, echo 0.25. Syllables: at 0.05 s for 0.12 s "oo-oh" 84→96 Hz; at 0.17 s for 1 s "uh-eh" 132→118 Hz; at 1.17 s for 0.52 s "eh-ee" 118→66 Hz. Plus 2 short s/k noises.
- at 0 s: deep brown rumble 200 Hz, 1.7 s long, strong, swells in over 0.05 s

```js
sayHulk: () => { rumble(1.7, .5, 200, { attack: .05 }); voice([[.05, .12, 84, 96, 'u', 'o', .7], [.17, 1.0, 132, 118, 'y', 'e'], [1.17, .52, 118, 66, 'e', 'i', .85]], { size: .80, growl: 31, rattle: .75, sub: .45, breath: .5, drive: 3.4, jit: 60, vol: .75, send: .25, hiss: [[0, .06, 900, .3], [1.62, .3, 5200, .3]] }); }
```

**`sayPharaoh`** · ensemble · fixed pitch  
*Plays:* The Cursed Pharaoh: "YOU WILL BE A WORTHY SACRIFICE!"  
*Original sound:* 2.81 s, level ×2.7  
- a synthetic throat, normal adult (size 0.88), strong, breath mixed in 0.25, an octave below mixed in 0.25, a fifth above mixed in 0.22, echo 0.75. Syllables: at 0 s for 0.17 s "oo" 108→104 Hz; at 0.2 s for 0.14 s "ee" 104→110 Hz; at 0.37 s for 0.15 s "ee" 112→106 Hz; at 0.55 s for 0.16 s "uh" 104→100 Hz; at 0.82 s for 0.34 s "oh-uh" 124→112 Hz; at 1.18 s for 0.2 s "ee" 106→100 Hz; at 1.44 s for 0.34 s "ah" 142→128 Hz; at 1.8 s for 0.16 s "ee" 116→108 Hz; at 2 s for 0.62 s "ah-ee" 104→74 Hz. Plus 3 short s/k noises.
- a synthetic throat, large (size 0.7), medium, rattling growl at 19 Hz, breath mixed in 1.4, echo 0.8. Syllables: at 0.03 s for 0.17 s "oo" 54→52 Hz; at 0.23 s for 0.14 s "ee" 52→55 Hz; at 0.4 s for 0.15 s "ee" 56→53 Hz; at 0.58 s for 0.16 s "uh" 52→50 Hz; at 0.85 s for 0.34 s "oh-uh" 62→56 Hz; at 1.21 s for 0.2 s "ee" 53→50 Hz; at 1.47 s for 0.34 s "ah" 71→64 Hz; at 1.83 s for 0.16 s "ee" 58→54 Hz; at 2.03 s for 0.62 s "ah-ee" 52→37 Hz.
- at 0 s: pure tone 740 Hz, 2.4 s long, faint, with echo
- at 0 s: pure tone 1110 Hz, 2.09 s long, faint, with echo
- at 0 s: pure tone 1480 Hz, 1.78 s long, faint, with echo

```js
sayPharaoh: () => { const S = [[0, .17, 108, 104, 'u'], [.2, .14, 104, 110, 'i'], [.37, .15, 112, 106, 'i'], [.55, .16, 104, 100, 'y'], [.82, .34, 124, 112, 'o', 'y'], [1.18, .2, 106, 100, 'i'], [1.44, .34, 142, 128, 'a'], [1.8, .16, 116, 108, 'i'], [2.0, .62, 104, 74, 'a', 'i']]; voice(S, { size: .88, sub: .25, fifth: .22, breath: .25, vol: .62, send: .75, jit: 10, wide: 14, hiss: [[1.34, .12, 5600, .2], [1.9, .1, 5200, .15], [2.56, .3, 5600, .2]] }); voice(S.map(q => [q[0] + .03, q[1], q[2] / 2, q[3] / 2, q[4], q[5], .8]), { size: .7, breath: 1.4, growl: 19, rattle: .4, vol: .32, send: .8 }); ring([740, 1110, 1480], 2.4, .02, { send: .6 }); }
```

**`sayOldman`** · ensemble · fixed pitch  
*Plays:* The Alpha Wolf still as a harmless old man: "YOU SHOULDN'T HAVE COME HERE!"  
*Original sound:* 1.82 s, level ×2.5  
- a synthetic throat, normal adult (size 1.08), strong, rattling growl at 43 Hz, breath mixed in 0.8, vibrato 7.5 Hz, echo 0.2. Syllables: at 0 s for 0.16 s "oo" 205→214 Hz; at 0.2 s for 0.3 s "oo-uh" 236→210 Hz; at 0.62 s for 0.16 s "ah" 196→190 Hz; at 0.82 s for 0.3 s "uh" 224→206 Hz; at 1.16 s for 0.5 s "ee-uh" 218→150 Hz. Plus 3 short s/k noises.

```js
sayOldman: () => voice([[0, .16, 205, 214, 'u'], [.2, .3, 236, 210, 'u', 'y'], [.62, .16, 196, 190, 'a'], [.82, .3, 224, 206, 'y'], [1.16, .5, 218, 150, 'i', 'y']], { size: 1.08, breath: .8, vib: 7.5, vibd: 95, jit: 80, growl: 43, rattle: .35, vol: .62, send: .2, body: .15, hiss: [[.15, .1, 3000, .16], [.72, .05, 2400, .2], [1.12, .05, 1500, .18]] })
```

**`sayCount`** · ensemble · fixed pitch  
*Plays:* The Count: "YOUR BLOOD SMELLS SWEET."  
*Original sound:* 2.53 s, level ×2.4  
- a synthetic throat, normal adult (size 0.94), strong, breath mixed in 0.3, vibrato 5 Hz, an octave below mixed in 0.2, echo 0.55. Syllables: at 0 s for 0.26 s "oh" 118→128 Hz; at 0.34 s for 0.5 s "uh" 142→106 Hz; at 1 s for 0.42 s "eh" 124→132 Hz; at 1.52 s for 0.85 s "ee" 146→84 Hz. Plus 4 short s/k noises.
- a synthetic throat, small or high (size 1.15), soft, breath mixed in 2.4, echo 0.9, pure sine, ghost-like. Syllables: at 0 s for 0.26 s "oh" 118→128 Hz; at 0.34 s for 0.5 s "uh" 142→106 Hz; at 1 s for 0.42 s "eh" 124→132 Hz; at 1.52 s for 0.85 s "ee" 146→84 Hz.

```js
sayCount: () => { const S = [[0, .26, 118, 128, 'o'], [.34, .5, 142, 106, 'y'], [1.0, .42, 124, 132, 'e'], [1.52, .85, 146, 84, 'i']]; voice(S, { size: .94, sub: .2, breath: .3, vib: 5, vibd: 22, vol: .6, send: .55, jit: 8, hiss: [[.3, .05, 700, .2], [.9, .14, 6200, .26], [1.4, .16, 6400, .3], [2.34, .08, 4200, .28]] }); voice(S, { size: 1.15, breath: 2.4, type: 'sine', body: 0, vol: .16, send: .9 }); }
```

**`sayDreamer`** · ensemble · fixed pitch  
*Plays:* The Drowned Dreamer (the bubble shows strange runes).  
*Original sound:* 3.11 s, level ×2  
- a synthetic throat, very large (size 0.62), strong, rattling growl at 38 Hz, an octave below mixed in 0.5, overdriven 2.4, echo 0.7. Syllables: at 0 s for 0.14 s "ah-ee" 80→99 Hz; at 0.18 s for 0.22 s "oo-oh" 83→63 Hz; at 0.43 s for 0.13 s "ee-oo" 86→82 Hz; at 0.6 s for 0.1 s "oo-mm" 129→125 Hz; at 0.8 s for 0.19 s "oh-oo" 93→98 Hz; at 1.03 s for 0.25 s "mm-ee" 77→89 Hz; at 1.31 s for 0.13 s "uh-ee" 129→181 Hz; at 1.48 s for 0.22 s "oh" 122→86 Hz; at 1.8 s for 0.18 s "oo-mm" 75→84 Hz; at 2.02 s for 0.16 s "oo-eh" 113→94 Hz; at 2.22 s for 0.2 s "oh-oo" 78→58 Hz; at 2.45 s for 0.16 s "ah-eh" 82→77 Hz; at 2.7 s for 0.2 s "ee-mm" 66→95 Hz.
- a synthetic throat, small or high (size 1.25), medium, rattling growl at 57 Hz, vibrato 11 Hz, echo 0.9. Syllables: at 0.05 s for 0.14 s "ee-ah" 232→266 Hz; at 0.23 s for 0.22 s "oh-oo" 242→171 Hz; at 0.48 s for 0.13 s "oo-ee" 248→222 Hz; at 0.65 s for 0.1 s "mm-oo" 375→336 Hz; at 0.85 s for 0.19 s "oo-oh" 271→265 Hz; at 1.08 s for 0.25 s "ee-mm" 223→239 Hz; at 1.36 s for 0.13 s "ee-uh" 373→488 Hz; at 1.53 s for 0.22 s "oh" 353→232 Hz; at 1.85 s for 0.18 s "mm-oo" 219→226 Hz; at 2.07 s for 0.16 s "eh-oo" 329→253 Hz; at 2.27 s for 0.2 s "oo-oh" 225→155 Hz; at 2.5 s for 0.16 s "eh-ah" 238→208 Hz; at 2.75 s for 0.2 s "mm-ee" 190→255 Hz.
- at 0 s: deep brown rumble 130 Hz, 2.4 s long, strong, swells in over 0.4 s
- from 0 to 2.4 s: 16 quick bits of pure tone, each about 0.09 s, between 195 and 580 Hz, soft, with echo

```js
sayDreamer: () => {
      const V = ['o', 'u', 'i', 'y', 'a', 'm', 'e'], S = []; let t = 0; for (let k = 0; k < 13; k++) { const d = .1 + .16 * MR(), f = 62 + 70 * MR(); S.push([t, d, f, f * rnd(.6, 1.6), pick(V), pick(V), rnd(.7, 1)]); t += d + (k % 4 === 3 ? .1 : .035); }
      voice(S, { size: .62, growl: 38, rattle: .8, sub: .5, jit: 90, wide: 30, drive: 2.4, vol: .6, send: .7 }); voice(S.map(q => [q[0] + .05, q[1], q[2] * 2.9, q[3] * 2.7, q[5], q[4], q[6]]), { size: 1.25, growl: 57, rattle: .9, vib: 11, vibd: 160, vol: .24, send: .9 }); for (let k = 0; k < 16; k++) { const f = rnd(180, 620); tone(f, .09, { t: at(k * .15 + rnd(0, .08)), slide: f * .9, vol: .12, send: .4 }); } rumble(2.4, .4, 130, { attack: .4 });
    }
```

**`sayFrank`** · ensemble · fixed pitch  
*Plays:* The Professor's Monster: "WHY AM I ALIVE?"  
*Original sound:* 3.16 s, level ×1.3  
- a synthetic throat, large (size 0.7), strong, rattling growl at 17 Hz, breath mixed in 0.9, an octave below mixed in 0.5, overdriven 1.6, echo 0.5. Syllables: at 0 s for 0.5 s "oo-ah" 74→70 Hz; at 0.62 s for 0.36 s "ah-mm" 72→68 Hz; at 1.12 s for 0.5 s "ah-ee" 78→70 Hz; at 1.86 s for 0.34 s "ah" 72→76 Hz; at 2.2 s for 0.8 s "ah-ee" 80→54 Hz. Plus 1 short s/k noises.

```js
sayFrank: () => { const S = [[0, .5, 74, 70, 'u', 'a'], [.62, .36, 72, 68, 'a', 'm'], [1.12, .5, 78, 70, 'a', 'i'], [1.86, .34, 72, 76, 'a'], [2.2, .8, 80, 54, 'a', 'i']]; voice(S, { size: .7, sub: .5, breath: .9, growl: 17, rattle: .42, drive: 1.6, jit: 20, wide: 14, vol: .7, send: .5, hiss: [[2.9, .2, 2200, .14]] }); }
```

**`sayShin`** · ensemble · fixed pitch  
*Plays:* The Shinigami: "OMAE WA MOU SHINDEIRU!" (written only; do not say the words and do not imitate any anime)  
*Original sound:* 2.82 s, level ×1.4  
- a synthetic throat, large (size 0.76), strong, rattling growl at 14 Hz, breath mixed in 1.7, an octave below mixed in 0.4, echo 0.85. Syllables: at 0 s for 0.2 s "oh" 96→98 Hz; at 0.22 s for 0.3 s "ah-eh" 100→94 Hz; at 0.6 s for 0.34 s "oo-ah" 94→90 Hz; at 1 s for 0.3 s "oh-oo" 92→96 Hz; at 1.46 s for 0.18 s "ee-mm" 100→98 Hz; at 1.66 s for 0.3 s "eh-ee" 104→96 Hz; at 2 s for 0.62 s "oo" 92→50 Hz. Plus 1 short s/k noises.
- a synthetic throat, normal adult (size 1.05), soft, breath mixed in 3, echo 0.9, pure sine, ghost-like. Syllables: at 0.04 s for 0.2 s "oh" 192→196 Hz; at 0.26 s for 0.3 s "ah-eh" 200→188 Hz; at 0.64 s for 0.34 s "oo-ah" 188→180 Hz; at 1.04 s for 0.3 s "oh-oo" 184→192 Hz; at 1.5 s for 0.18 s "ee-mm" 200→196 Hz; at 1.7 s for 0.3 s "eh-ee" 208→192 Hz; at 2.04 s for 0.62 s "oo" 184→100 Hz.

```js
sayShin: () => { const S = [[0, .2, 96, 98, 'o'], [.22, .3, 100, 94, 'a', 'e'], [.6, .34, 94, 90, 'u', 'a'], [1.0, .3, 92, 96, 'o', 'u'], [1.46, .18, 100, 98, 'i', 'm'], [1.66, .3, 104, 96, 'e', 'i'], [2.0, .62, 92, 50, 'u']]; voice(S, { size: .76, sub: .4, breath: 1.7, growl: 14, rattle: .5, jit: 12, wide: 18, vol: .7, send: .85, hiss: [[1.38, .1, 3600, .2]] }); voice(S.map(q => [q[0] + .04, q[1], q[2] * 2, q[3] * 2, q[4], q[5]]), { size: 1.05, breath: 3, type: 'sine', body: 0, vol: .18, send: .9 }); }
```

**`sayJack`** · ensemble · fixed pitch  
*Plays:* Jack the Reaper: "IT'S TIME FOR THE HARVEST!"  
*Original sound:* 3.04 s, level ×1.6  
- a synthetic throat, normal adult (size 0.9), strong, rattling growl at 27 Hz, breath mixed in 1.3, an octave below mixed in 0.3, overdriven 2, echo 0.6. Syllables: at 0 s for 0.16 s "ee" 150→158 Hz; at 0.2 s for 0.3 s "ah-ee" 160→128 Hz; at 0.62 s for 0.16 s "oh" 132→138 Hz; at 0.84 s for 0.12 s "uh" 134→126 Hz; at 1.02 s for 0.46 s "ah" 172→138 Hz; at 1.56 s for 0.62 s "eh-ee" 132→78 Hz. Plus 2 short s/k noises.
- a synthetic throat, normal adult (size 1), medium, rattling growl at 41 Hz, breath mixed in 1, overdriven 2, echo 0.5. Syllables: at 2.42 s for 0.09 s "ah" 210→172 Hz; at 2.54 s for 0.09 s "eh-ah" 190→156 Hz; at 2.66 s for 0.09 s "ah" 170→140 Hz; at 2.79 s for 0.09 s "eh-ah" 150→124 Hz.

```js
sayJack: () => { const S = [[0, .16, 150, 158, 'i'], [.2, .3, 160, 128, 'a', 'i'], [.62, .16, 132, 138, 'o'], [.84, .12, 134, 126, 'y'], [1.02, .46, 172, 138, 'a'], [1.56, .62, 132, 78, 'e', 'i']]; voice(S, { size: .9, sub: .3, breath: 1.3, growl: 27, rattle: .62, drive: 2, jit: 46, wide: 16, vol: .6, send: .6, hiss: [[.16, .06, 5200, .16], [2.12, .16, 5200, .2]] }); voice([2.42, 2.54, 2.66, 2.79].map((d, i) => [d, .085, 210 - i * 20, 172 - i * 16, i % 2 ? 'e' : 'a', 'a']), { size: 1, growl: 41, rattle: .6, breath: 1, drive: 2, vol: .34, send: .5 }); }
```

**`sayReaper`** · ensemble · fixed pitch  
*Plays:* Death (road boss): "I HAVE BEEN LOOKING FOR YOU…"  
*Original sound:* 2.64 s, level ×1.6  
- a synthetic throat, large (size 0.76), strong, rattling growl at 15 Hz, breath mixed in 1.6, an octave below mixed in 0.4, echo 0.85. Syllables: at 0 s for 0.4 s "ah-ee" 92→88 Hz; at 0.46 s for 0.26 s "oh" 88→84 Hz; at 0.86 s for 0.16 s "uh" 86→84 Hz; at 1.08 s for 0.5 s "ah" 104→90 Hz; at 1.64 s for 0.8 s "eh-ee" 88→50 Hz. Plus 2 short s/k noises.
- a synthetic throat, normal adult (size 1.05), soft, breath mixed in 3, echo 0.9, pure sine, ghost-like. Syllables: at 0.04 s for 0.4 s "ah-ee" 184→176 Hz; at 0.5 s for 0.26 s "oh" 176→168 Hz; at 0.9 s for 0.16 s "uh" 172→168 Hz; at 1.12 s for 0.5 s "ah" 208→180 Hz; at 1.68 s for 0.8 s "eh-ee" 176→100 Hz.
- at 0 s: pure tone 110 Hz, 2.6 s long, soft, swells in over 0.4 s, with echo

```js
sayReaper: () => { const S = [[0, .4, 92, 88, 'a', 'i'], [.46, .26, 88, 84, 'o'], [.86, .16, 86, 84, 'y'], [1.08, .5, 104, 90, 'a'], [1.64, .8, 88, 50, 'e', 'i']]; voice(S, { size: .76, sub: .4, breath: 1.6, growl: 15, rattle: .5, jit: 12, wide: 18, vol: .7, send: .85, hiss: [[1.34, .08, 2400, .2], [2.3, .4, 5200, .22]] }); voice(S.map(q => [q[0] + .04, q[1], q[2] * 2, q[3] * 2, q[4], q[5]]), { size: 1.05, breath: 3, type: 'sine', body: 0, vol: .18, send: .9 }); tone(110, 2.6, { type: 'sine', vol: .1, attack: .4, send: .8 }); }
```

**`sayDrake`** · ensemble · fixed pitch  
*Plays:* The Infernal Drake: "YOU HAVE MET YOUR DOOM!"  
*Original sound:* 2.41 s, level ×1  
- a synthetic throat, very large (size 0.58), strong, rattling growl at 25 Hz, breath mixed in 0.7, an octave below mixed in 0.6, overdriven 3.2, echo 0.5. Syllables: at 0 s for 0.22 s "oo" 70→74 Hz; at 0.27 s for 0.2 s "ah" 78→70 Hz; at 0.52 s for 0.26 s "eh" 80→72 Hz; at 0.9 s for 0.24 s "oh" 72→78 Hz; at 1.2 s for 1.05 s "oo-mm" 92→44 Hz. Plus 3 short s/k noises.
- at 0 s: deep brown rumble 170 Hz, 2.3 s long, strong, swells in over 0.1 s
- at 0 s: crackle of scattered sharp snaps 1400 Hz, 2.1 s long, medium, swells in over 0.2 s

```js
sayDrake: () => { voice([[0, .22, 70, 74, 'u'], [.27, .2, 78, 70, 'a'], [.52, .26, 80, 72, 'e'], [.9, .24, 72, 78, 'o'], [1.2, 1.05, 92, 44, 'u', 'm']], { size: .58, growl: 25, rattle: .7, sub: .6, breath: .7, drive: 3.2, jit: 45, wide: 20, vol: .82, send: .5, hiss: [[.46, .04, 3600, .2], [.76, .06, 4200, .24], [1.17, .04, 1400, .3]] }); rumble(2.3, .7, 170, { attack: .1 }); crackle(2.1, .22, 1400, { attack: .2 }); }
```

**`sayGod`** · ensemble · fixed pitch  
*Plays:* The Fallen Deity: "I'VE HAD ENOUGH OF YOU, HEATHEN!"  
*Original sound:* 2.78 s, level ×1.1  
- a synthetic throat, large (size 0.74), strong, rattling growl at 21 Hz, an octave below mixed in 0.4, a fifth above mixed in 0.16, overdriven 2.6, echo 0.7. Syllables: at 0 s for 0.2 s "ah-ee" 104→100 Hz; at 0.23 s for 0.16 s "ah" 100→98 Hz; at 0.42 s for 0.17 s "ee" 100→104 Hz; at 0.62 s for 0.32 s "uh" 126→112 Hz; at 1.02 s for 0.14 s "oh" 102→100 Hz; at 1.18 s for 0.28 s "oo" 112→100 Hz; at 1.62 s for 0.36 s "ee" 158→140 Hz; at 2 s for 0.62 s "eh-uh" 128→68 Hz. Plus 2 short s/k noises.
- at 0 s: muffled noise (below) 240 Hz sweeping down to 70, 2.2 s long, strong, with echo
- at 0 s: deep brown rumble 150 Hz, 2.4 s long, strong, swells in over 0.04 s
- at 1.6 s: crackle of scattered sharp snaps 2400 Hz, 0.5 s long, strong

```js
sayGod: () => { const S = [[0, .2, 104, 100, 'a', 'i'], [.23, .16, 100, 98, 'a'], [.42, .17, 100, 104, 'i'], [.62, .32, 126, 112, 'y'], [1.02, .14, 102, 100, 'o'], [1.18, .28, 112, 100, 'u'], [1.62, .36, 158, 140, 'i'], [2.0, .62, 128, 68, 'e', 'y']]; voice(S, { size: .74, sub: .4, fifth: .16, growl: 21, rattle: .25, drive: 2.6, vol: .8, send: .7, wide: 16, jit: 14, hiss: [[1.5, .12, 1900, .3], [.92, .1, 5200, .16]] }); noise(2.2, { f: 240, slide: 70, vol: .5, attack: .02, send: .3 }); rumble(2.4, .9, 150, { attack: .04 }); crackle(.5, .5, 2400, { t: at(1.6) }); }
```

**`sayMurderer`** · ensemble · fixed pitch  
*Plays:* The Masked Murderer (road boss): "YOU WILL BE A FINE ADDITION TO MY COLLECTION!"  
*Original sound:* 3.8 s  
- a synthetic throat, large (size 0.72), strong, rattling growl at 24 Hz, breath mixed in 1.1, an octave below mixed in 0.5, overdriven 1.6, echo 0.6. Syllables: at 0 s for 0.3 s "oo" 88→84 Hz; at 0.34 s for 0.22 s "ee" 84→88 Hz; at 0.6 s for 0.3 s "ee" 86→80 Hz; at 1 s for 0.16 s "ah" 90→88 Hz; at 1.2 s for 0.42 s "ah-ee" 98→82 Hz; at 1.7 s for 0.18 s "ah" 84→86 Hz; at 1.92 s for 0.4 s "ee-oh" 92→78 Hz; at 2.42 s for 0.16 s "oo" 82→80 Hz; at 2.6 s for 0.3 s "ah-ee" 86→76 Hz; at 2.94 s for 0.7 s "eh-oh" 90→56 Hz.

```js
sayMurderer: () => { const S = [[0, .3, 88, 84, 'u'], [.34, .22, 84, 88, 'i'], [.6, .3, 86, 80, 'i'], [1.0, .16, 90, 88, 'a'], [1.2, .42, 98, 82, 'a', 'i'], [1.7, .18, 84, 86, 'a'], [1.92, .4, 92, 78, 'i', 'o'], [2.42, .16, 82, 80, 'u'], [2.6, .3, 86, 76, 'a', 'i'], [2.94, .7, 90, 56, 'e', 'o']]; voice(S, { size: .72, sub: .5, breath: 1.1, growl: 24, rattle: .4, jit: 14, wide: 20, vol: .7, send: .6, drive: 1.6 }); }
```

**`sayWitch`** · ensemble · fixed pitch  
*Plays:* The Swamp Witch: "DOUBLE, DOUBLE, TOIL AND TROUBLE…" in a sing-song rhyme.  
*Original sound:* 4.7 s  
- a synthetic throat, small or high (size 1.2), strong, rattling growl at 36 Hz, breath mixed in 0.8, vibrato 7 Hz, overdriven 1.6, echo 0.45. Syllables: at 0 s for 0.16 s "ah-ee" 292→284 Hz; at 0.2 s for 0.16 s "oo" 336→232 Hz; at 0.5 s for 0.16 s "ah" 264→247 Hz; at 0.7 s for 0.16 s "oo-ee" 267→273 Hz; at 1 s for 0.3 s "oh" 337→213 Hz; at 1.38 s for 0.1 s "ah" 289→290 Hz; at 1.52 s for 0.16 s "ah-ee" 250→219 Hz; at 1.74 s for 0.3 s "oo" 323→264 Hz; at 2.3 s for 0.16 s "ah" 314→258 Hz; at 2.5 s for 0.26 s "ah-ee" 247→223 Hz; at 2.84 s for 0.24 s "eh" 299→288 Hz; at 3.12 s for 0.1 s "oo" 333→211 Hz; at 3.28 s for 0.3 s "oh-ee" 259→278 Hz; at 3.64 s for 0.16 s "oo" 273→240 Hz; at 3.86 s for 0.22 s "ah" 338→178 Hz; at 4.12 s for 0.42 s "oo-ee" 282→220 Hz. Plus 3 short s/k noises.

```js
sayWitch: () => { const W_ = [[0, .16, 'a'], [.2, .16, 'u'], [.5, .16, 'a'], [.7, .16, 'u'], [1.0, .3, 'o'], [1.38, .1, 'a'], [1.52, .16, 'a'], [1.74, .3, 'u'], [2.3, .16, 'a'], [2.5, .26, 'a'], [2.84, .24, 'e'], [3.12, .1, 'u'], [3.28, .3, 'o'], [3.64, .16, 'u'], [3.86, .22, 'a'], [4.12, .42, 'u']]; voice(W_.map(([t, d, v], i) => [t, d, 292 + 46 * Math.sin(i * 1.9), 250 + 40 * Math.sin(i * 2.6 + 1) - (i > 13 ? 60 : 0), v, i % 3 ? v : 'i']), { size: 1.2, growl: 36, rattle: .6, breath: .8, jit: 60, vib: 7, vibd: 50, drive: 1.6, vol: .55, send: .45, hiss: [[1.5, .08, 4200, .16], [3.1, .1, 5200, .18], [3.8, .1, 5600, .2]] }); }
```

**`sayBaron`** · ensemble · fixed pitch  
*Plays:* The Betrayed Baron: "ARE YOU HERE TO END MY TORTURE?"  
*Original sound:* 3.48 s  
- a synthetic throat, large (size 0.84), strong, breath mixed in 0.5, vibrato 4.6 Hz, an octave below mixed in 0.3, overdriven 1.2, echo 0.8. Syllables: at 0 s for 0.22 s "ah" 118→112 Hz; at 0.28 s for 0.3 s "oo" 122→110 Hz; at 0.66 s for 0.34 s "ee" 114→108 Hz; at 1.1 s for 0.2 s "oo" 112→120 Hz; at 1.36 s for 0.4 s "eh" 128→112 Hz; at 1.84 s for 0.26 s "ah-ee" 112→104 Hz; at 2.2 s for 0.36 s "oh" 124→108 Hz; at 2.62 s for 0.7 s "oo" 112→78 Hz.
- a synthetic throat, normal adult (size 1.05), soft, breath mixed in 2.6, echo 1, pure sine, ghost-like. Syllables: at 0 s for 0.22 s "ah" 118→112 Hz; at 0.28 s for 0.3 s "oo" 122→110 Hz; at 0.66 s for 0.34 s "ee" 114→108 Hz; at 1.1 s for 0.2 s "oo" 112→120 Hz; at 1.36 s for 0.4 s "eh" 128→112 Hz; at 1.84 s for 0.26 s "ah-ee" 112→104 Hz; at 2.2 s for 0.36 s "oh" 124→108 Hz; at 2.62 s for 0.7 s "oo" 112→78 Hz.

```js
sayBaron: () => { const S = [[0, .22, 118, 112, 'a'], [.28, .3, 122, 110, 'u'], [.66, .34, 114, 108, 'i'], [1.1, .2, 112, 120, 'u'], [1.36, .4, 128, 112, 'e'], [1.84, .26, 112, 104, 'a', 'i'], [2.2, .36, 124, 108, 'o'], [2.62, .7, 112, 78, 'u']]; voice(S, { size: .84, sub: .3, breath: .5, vib: 4.6, vibd: 16, jit: 8, vol: .62, send: .8, drive: 1.2 }); voice(S, { size: 1.05, breath: 2.6, type: 'sine', body: 0, vol: .2, send: 1 }); }
```

**`sayTux`** · ensemble · fixed pitch  
*Plays:* The carnival showman, frightened, before the Doll takes him: "It's not me I swear!"  
*Original sound:* 2.08 s, level ×1.1  
- a synthetic throat, normal adult (size 1.06), strong, breath mixed in 0.8, vibrato 8 Hz, overdriven 1.6, echo 0.4. Syllables: at 0 s for 0.14 s "ee" 236→250 Hz; at 0.16 s for 0.3 s "oh" 270→230 Hz; at 0.5 s for 0.36 s "ee" 300→260 Hz; at 0.98 s for 0.3 s "ah-ee" 262→330 Hz; at 1.3 s for 0.62 s "eh-ah" 350→210 Hz.

```js
sayTux: () => voice([[0, .14, 236, 250, 'i'], [.16, .3, 270, 230, 'o'], [.5, .36, 300, 260, 'i'], [.98, .3, 262, 330, 'a', 'i'], [1.3, .62, 350, 210, 'e', 'a']], { size: 1.06, breath: .8, vib: 8, vibd: 34, jit: 60, drive: 1.6, vol: .55, send: .4 })
```

**`sayWoman`** · ensemble · fixed pitch  
*Plays:* A woman on the road calling "Help!" before the Masked Murderer.  
*Original sound:* 0.76 s  
- a synthetic throat, small or high (size 1.22), strong, breath mixed in 0.7, vibrato 9 Hz, echo 0.5. Syllables: at 0 s for 0.1 s "eh" 420→470 Hz; at 0.1 s for 0.5 s "eh-oo" 520→380 Hz.

```js
sayWoman: () => voice([[0, .1, 420, 470, 'e'], [.1, .5, 520, 380, 'e', 'u']], { size: 1.22, breath: .7, vib: 9, vibd: 60, jit: 60, vol: .55, send: .5 })
```

**`sayTeacher`** · ensemble · fixed pitch  
*Plays:* The old swordsman instructor praising or talking in the tutorial.  
*Original sound:* 1.24 s  
- a synthetic throat, normal adult (size 1.1), strong, breath mixed in 0.4, vibrato 5 Hz, echo 0.12. Syllables: at 0 s for 0.16 s "ah" 118→124 Hz; at 0.22 s for 0.2 s "oh" 128→112 Hz; at 0.5 s for 0.16 s "eh" 120→126 Hz; at 0.74 s for 0.34 s "ah-oh" 116→92 Hz.

```js
sayTeacher: () => voice([[0, .16, 118, 124, 'a'], [.22, .2, 128, 112, 'o'], [.5, .16, 120, 126, 'e'], [.74, .34, 116, 92, 'a', 'o']], { size: 1.1, breath: .4, vib: 5, vibd: 14, jit: 14, vol: .5, send: .12, body: .3 })
```

**`sayPilgrim`** · ensemble · fixed pitch  
*Plays:* The stranger on the road, and the dying angel: "I cannot offer much…" / "Please… take this…"  
*Original sound:* 3.31 s  
- a synthetic throat, normal adult (size 1), strong, breath mixed in 0.7, vibrato 6 Hz, echo 0.35. Syllables: at 0 s for 0.2 s "ah" 150→158 Hz; at 0.3 s for 0.3 s "ah-oh" 170→146 Hz; at 0.75 s for 0.24 s "oh" 152→160 Hz; at 1.05 s for 0.3 s "oo" 166→140 Hz; at 1.6 s for 0.3 s "ah" 156→170 Hz; at 2 s for 0.3 s "ee" 172→148 Hz; at 2.45 s for 0.7 s "ah-ee" 158→116 Hz.

```js
sayPilgrim: () => voice([[0, .2, 150, 158, 'a'], [.3, .3, 170, 146, 'a', 'o'], [.75, .24, 152, 160, 'o'], [1.05, .3, 166, 140, 'u'], [1.6, .3, 156, 170, 'a'], [2.0, .3, 172, 148, 'i'], [2.45, .7, 158, 116, 'a', 'i']], { size: 1.0, breath: .7, vib: 6, vibd: 40, jit: 30, vol: .5, send: .35, body: .2 })
```

**`sayDealer`** · ensemble · fixed pitch  
*Plays:* The potion seller on the road: "This potion will give you extraordinary health…"  
*Original sound:* 3.11 s  
- a synthetic throat, normal adult (size 0.98), strong, breath mixed in 0.35, vibrato 5 Hz, echo 0.25. Syllables: at 0 s for 0.16 s "ee" 168→190 Hz; at 0.22 s for 0.22 s "oh" 196→170 Hz; at 0.5 s for 0.3 s "oo" 184→210 Hz; at 0.95 s for 0.16 s "eh" 176→190 Hz; at 1.2 s for 0.4 s "ah-oh" 220→168 Hz; at 1.75 s for 0.2 s "eh" 178→196 Hz; at 2.05 s for 0.2 s "ah" 190→200 Hz; at 2.35 s for 0.6 s "ah-ee" 196→268 Hz.

```js
sayDealer: () => voice([[0, .16, 168, 190, 'i'], [.22, .22, 196, 170, 'o'], [.5, .3, 184, 210, 'u'], [.95, .16, 176, 190, 'e'], [1.2, .4, 220, 168, 'a', 'o'], [1.75, .2, 178, 196, 'e'], [2.05, .2, 190, 200, 'a'], [2.35, .6, 196, 268, 'a', 'i']], { size: .98, breath: .35, vib: 5, vibd: 30, jit: 14, vol: .5, send: .25, body: .3 })
```


## 18. Boss entrances and boss moments

**`boss`** · effects · fixed pitch  
*Plays:* A boss's name appears across the screen; also when a boss enters its second, raging half. Fixed pitch.  
*Original sound:* 2.1 s, level ×4.5  
- at 0 s: rough bright tone 65 Hz sliding down to 55, 1.4 s long, medium, swells in over 0.1 s, dulled above 400 Hz
- at 0 s: muffled noise (below) 250 Hz, 1.2 s long, medium, swells in over 0.3 s
- at 0.35 s: rough bright tone 60 Hz sliding down to 50, 1.4 s long, medium, swells in over 0.1 s, dulled above 400 Hz
- at 0.7 s: rough bright tone 55 Hz sliding down to 45, 1.4 s long, medium, swells in over 0.1 s, dulled above 400 Hz

```js
boss: () => { for (let i = 0; i < 3; i++) tone(65 - i * 5, 1.4, { t: at(i * .35), type: 'sawtooth', slide: -10, vol: .25, lp: 400, attack: .1 }); noise(1.2, { f: 250, vol: .3, attack: .3 }); }
```

**`bossdie`** · effects  
*Plays:* A boss is defeated, slow motion and flash.  
*Original sound:* 0.98 s, level ×3.33  
- from 0 to 0.98 s: 5 quick bits of rough bright tone, each about 0.5 s, between 64 and 120 Hz, medium, dulled above 600 Hz
- from 0 to 0.88 s: 5 quick bits of muffled noise (below), each about 0.4 s, between 900 and 900 Hz, medium

```js
bossdie: () => { for (let i = 0; i < 5; i++) { const t = at(i * .12); tone(120 - i * 14, .5, { t, type: 'sawtooth', slide: -60, vol: .25, lp: 600 }); noise(.4, { t, f: 900, slide: 80, vol: .3 }); } }
```

**`falling`** · effects  
*Plays:* Something huge falling from the sky (the Giant's coffin, the Count's coffin, Drake, Gargoyle). Swells.  
*Original sound:* 1.2 s, level ×0.75  
- at 0 s: pure tone 1500 Hz sliding down to 260, 1.15 s long, soft, swells in over 0.3 s
- at 0 s: band of air noise (around) 1900 Hz sweeping down to 260, 1.15 s long, medium, swells in over 0.5 s
- at 0 s: deep brown rumble 120 Hz, 1.2 s long, medium, swells in over 0.6 s

```js
falling: () => { tone(1500, 1.15, { slide: -1240, vol: .12, attack: .3 }); noise(1.15, { type: 'bandpass', f: 1900, slide: 260, q: 1.4, vol: .22, attack: .5 }); rumble(1.2, .3, 120, { attack: .6 }); }
```

**`slam`** · effects  
*Plays:* Any big crash onto the ground: bosses landing, lava slam, heavy stomps. Very common with bosses.  
*Original sound:* 0.6 s, level ×2.5  
- at 0 s: pure tone 60 Hz sliding down to 25, 0.6 s long, strong
- at 0 s: muffled noise (below) 1100 Hz sweeping down to 120, 0.5 s long, strong
- at 0 s: deep brown rumble 200 Hz, 0.5 s long, strong

```js
slam: () => { tone(60, .6, { slide: -35, vol: .6 }); noise(.5, { f: 1100, slide: 120, vol: .6 }); rumble(.5, .5, 200); }
```

**`graveSlam`** · ensemble  
*Plays:* The Grave Giant's coffin crashing down in the entrance.  
*Before Codex:* this was not a separate sound. The game played `slam` here, so it must sound the same as `slam`.

**`quake`** · effects  
*Plays:* The ground breaks or shakes (breaking street, beam charge-up, heavy slam, turning to stone).  
*Original sound:* 2 s, level ×1.01  
- at 0 s: deep brown rumble 150 Hz, 2 s long, strong, swells in over 0.05 s
- at 0 s: pure tone 44 Hz sliding down to 30, 1.7 s long, strong, wobbling 9 times a second
- at 0 s: muffled noise (below) 1400 Hz sweeping down to 120, 0.18 s long, strong
- from 0 to 1.7 s: 8 quick bits of band of air noise (around), each about 0.29 s, between 295 and 865 Hz, strong, swells in over 0.06 s

```js
quake: () => { rumble(2, 1.3, 150, { attack: .05 }); tone(44, 1.7, { slide: -14, vib: 9, vol: .5 }); noise(.18, { f: 1400, slide: 120, vol: .6 }); noise(1.7, { type: 'bandpass', f: 330, slide: 190, q: .8, vol: .5, attack: .06 }); for (let i = 0; i < 7; i++) noise(.09, { t: at(rnd(.12, 1.3)), type: 'bandpass', f: rnd(260, 900), q: 1.6, vol: rnd(.2, .42) }); }
```

**`boom`** · effects  
*Plays:* Explosions (grenade-like barrels, pumpkin bombs, entrances).  
*Original sound:* 1 s, level ×1.54  
- at 0 s: muffled noise (below) 6500 Hz sweeping down to 1500, 0.06 s long, strong
- at 0 s: muffled noise (below) 1500 Hz sweeping down to 80, 0.6 s long, strong
- at 0 s: pure tone 96 Hz sliding down to 36, 0.6 s long, strong
- at 0 s: deep brown rumble 300 Hz, 1 s long, strong
- at 0.08 s: crackle of scattered sharp snaps 1700 Hz, 0.8 s long, strong

```js
boom: () => { noise(.06, { f: 6500, slide: 1500, vol: .45 }); tone(96, .6, { slide: -60, vol: .55 }); rumble(1, .9, 300); noise(.6, { f: 1500, slide: 80, vol: .4 }); crackle(.8, .5, 1700, { t: at(.08) }); }
```

**`blast`** · ensemble  
*Plays:* Jane's grenade, Jasper's explosive flask and beaker, bursting corpses.  
*Before Codex:* this was not a separate sound. The game played `boom` here, so it must sound the same as `boom`.

**`giant`** · effects  
*Plays:* A giant's enormous swing (Grave Giant, Monster, Deity).  
*Original sound:* 0.6 s, level ×1.58  
- at 0 s: deep brown rumble 260 Hz, 0.6 s long, strong, swells in over 0.2 s
- at 0 s: band of air noise (around) 120 Hz sweeping up to 760, 0.5 s long, strong, swells in over 0.2 s
- at 0 s: pure tone 48 Hz sliding up to 82, 0.5 s long, medium, swells in over 0.18 s

```js
giant: () => { rumble(.6, .5, 260, { attack: .2 }); noise(.5, { type: 'bandpass', f: 120, slide: 760, q: .8, vol: .55, attack: .2 }); tone(48, .5, { slide: 34, vol: .3, attack: .18 }); }
```

**`roar`** · effects  
*Plays:* Big monsters roaring (wolves, drake, gargoyle, monster, Deity and road beasts).  
*Original sound:* 1.3 s, level ×1.52  
- at 0 s: rough bright tone 58 Hz sliding down to 41, 1.3 s long, medium, swells in over 0.1 s, wobbling 21 times a second, dulled above 620 Hz
- at 0 s: rough bright tone 87 Hz sliding down to 61, 1.3 s long, medium, swells in over 0.1 s, wobbling 21 times a second, dulled above 620 Hz
- at 0 s: band of air noise (around) 520 Hz sweeping down to 240, 1.2 s long, medium, swells in over 0.1 s
- at 0 s: deep brown rumble 240 Hz, 1.2 s long, strong, swells in over 0.08 s

```js
roar: () => { [58, 87].forEach(f => tone(f, 1.3, { type: 'sawtooth', slide: -f * .3, vib: 21, vol: .26, lp: 620, attack: .1 })); noise(1.2, { type: 'bandpass', f: 520, slide: 240, q: 1, vol: .34, attack: .1 }); rumble(1.2, .6, 240, { attack: .08 }); }
```

**`growl`** · ensemble  
*Plays:* Beasts warning (werewolf transform, Beast, Lurker).  
*Original sound:* 0.9 s, level ×0.8  
- at 0 s: rough bright tone 74 Hz sliding up to 114, 0.9 s long, medium, swells in over 0.1 s, wobbling 26 times a second, dulled above 620 Hz
- at 0 s: band of air noise (around) 300 Hz sweeping up to 700, 0.9 s long, medium, swells in over 0.15 s

```js
growl: () => { tone(74, .9, { type: 'sawtooth', slide: 40, vib: 26, vol: .3, lp: 620, attack: .1 }); noise(.9, { type: 'bandpass', f: 300, slide: 700, q: 1.4, vol: .24, attack: .15 }); }
```

**`drake`** · ensemble  
*Plays:* The Infernal Drake's great roar and its dive.  
*Original sound:* 1.9 s, level ×0.95  
- a synthetic throat, very large (size 0.56), strong, rattling growl at 24 Hz, breath mixed in 1.3, an octave below mixed in 0.6, overdriven 4, echo 0.4. Syllables: at 0 s for 0.34 s "oh-ah" 60→128 Hz; at 0.34 s for 0.8 s "ah-eh" 128→96 Hz; at 1.14 s for 0.6 s "eh-oh" 96→42 Hz.
- at 0 s: deep brown rumble 210 Hz, 1.7 s long, strong, swells in over 0.1 s
- at 0 s: band of air noise (around) 460 Hz sweeping down to 230, 1.5 s long, medium, swells in over 0.15 s
- at 0 s: crackle of scattered sharp snaps 1500 Hz, 1.4 s long, medium, swells in over 0.3 s

```js
drake: () => { voice([[0, .34, 60, 128, 'o', 'a', .8], [.34, .8, 128, 96, 'a', 'e'], [1.14, .6, 96, 42, 'e', 'o', .8]], { size: .56, growl: 24, rattle: .85, sub: .6, breath: 1.3, drive: 4, jit: 80, wide: 26, vol: .8, send: .4 }); rumble(1.7, .8, 210, { attack: .1 }); noise(1.5, { type: 'bandpass', f: 460, slide: 230, q: .8, vol: .34, attack: .15 }); crackle(1.4, .3, 1500, { attack: .3 }); }
```

**`scream`** · ensemble  
*Plays:* A human scream: the old man turning into a wolf; victims in entrances.  
*Original sound:* 1 s, level ×1.4  
- at 0 s: rough bright tone 430 Hz sliding up to 690, 0.95 s long, soft, swells in over 0.05 s, wobbling 14 times a second, dulled above 1900 Hz, with echo
- at 0 s: rough bright tone 310 Hz sliding down to 190, 1 s long, soft, swells in over 0.06 s, wobbling 19 times a second, dulled above 1200 Hz
- at 0 s: band of air noise (around) 1500 Hz sweeping down to 800, 0.9 s long, soft, swells in over 0.08 s

```js
scream: () => { tone(430, .95, { type: 'sawtooth', slide: 260, vib: 14, vol: .12, lp: 1900, attack: .05, send: .3 }); tone(310, 1.0, { type: 'sawtooth', slide: -120, vib: 19, vol: .12, lp: 1200, attack: .06 }); noise(.9, { type: 'bandpass', f: 1500, slide: 800, q: 1.6, vol: .14, attack: .08 }); }
```

**`bones`** · effects  
*Plays:* Bones cracking (werewolf transformation, giant bone landing, doll's head turning).  
*Original sound:* 0.25 s, level ×1.8  
- from 0 to 0.23 s: 5 quick bits of band of air noise (around), each about 0.03 s, between 1300 and 2980 Hz, strong
- from 0 to 0.25 s: 5 quick bits of soft hollow tone, each about 0.05 s, between 134 and 190 Hz, medium

```js
bones: () => { [0, .05, .09, .16, .2].forEach((d, i) => { noise(.03, { t: at(d), type: 'bandpass', f: 1300 + i * 420, q: 2.2, vol: .5 }); tone(190 - i * 14, .05, { t: at(d), type: 'triangle', slide: -90, vol: .24 }); }); }
```

**`heart`** · ensemble  
*Plays:* Heartbeat in tense entrances; Jerome healing by a marked kill.  
*Original sound:* 0.37 s, level ×1.1  
- at 0 s: pure tone 58 Hz sliding down to 38, 0.16 s long, strong
- at 0.17 s: pure tone 50 Hz sliding down to 32, 0.2 s long, strong

```js
heart: () => { tone(58, .16, { slide: -20, vol: .5 }); tone(50, .2, { t: at(.17), slide: -18, vol: .4 }); }
```

**`tear`** · ensemble  
*Plays:* Something ripping open (wolf skin, Jack bursting up).  
*Original sound:* 0.5 s, level ×1.6  
- at 0 s: crackle of scattered sharp snaps 2600 Hz, 0.5 s long, strong
- at 0 s: band of air noise (around) 900 Hz sweeping up to 3600, 0.4 s long, strong
- at 0 s: rough bright tone 90 Hz sliding down to 50, 0.5 s long, medium, wobbling 22 times a second, dulled above 500 Hz

```js
tear: () => { crackle(.5, .5, 2600); noise(.4, { type: 'bandpass', f: 900, slide: 3600, q: 1, vol: .4 }); tone(90, .5, { type: 'sawtooth', slide: -40, vib: 22, vol: .24, lp: 500 }); }
```

**`sunCharge`** · ensemble  
*Plays:* The Pharaoh or a laser gathering light. Swells.  
*Original sound:* 1 s, level ×1.55  
- at 0 s: rough bright tone 220 Hz sliding up to 792, 1 s long, faint, swells in over 0.75 s, dulled above 2200 Hz
- at 0 s: rough bright tone 331 Hz sliding up to 1192, 1 s long, faint, swells in over 0.75 s, dulled above 2200 Hz
- at 0 s: band of air noise (around) 900 Hz sweeping up to 5200, 1 s long, soft, swells in over 0.8 s

```js
sunCharge: () => { [220, 331].forEach(f => tone(f, 1, { type: 'sawtooth', slide: f * 2.6, vol: .08, lp: 2200, attack: .75 })); noise(1, { type: 'bandpass', f: 900, slide: 5200, q: 2, vol: .14, attack: .8 }); }
```

**`sunbeam`** · ensemble  
*Plays:* Beam of sunlight striking down.  
*Original sound:* 0.8 s, level ×1.77  
- at 0 s: 4 rough bright tones together at 220 Hz, 277 Hz, 330 Hz, 441 Hz, longest 0.75 s, faint, wobbling 11 times a second, dulled above 3000 Hz
- at 0 s: thin hiss (above) 2800 Hz, 0.6 s long, soft
- at 0 s: pure tone 70 Hz sliding down to 40, 0.6 s long, strong
- at 0 s: deep brown rumble 260 Hz, 0.8 s long, strong

```js
sunbeam: () => { [220, 277, 330, 441].forEach(f => tone(f, .75, { type: 'sawtooth', vol: .09, lp: 3000, vib: 11 })); noise(.6, { type: 'highpass', f: 2800, vol: .2 }); tone(70, .6, { slide: -30, vol: .5 }); rumble(.8, .6, 260); }
```

**`pillar`** · ensemble  
*Plays:* A fire pillar bursting from the ground.  
*Original sound:* 0.7 s, level ×2.3  
- at 0 s: deep brown rumble 200 Hz, 0.7 s long, strong
- at 0 s: muffled noise (below) 220 Hz sweeping up to 3000, 0.6 s long, strong, swells in over 0.06 s
- at 0 s: pure tone 52 Hz sliding up to 110, 0.55 s long, strong
- at 0 s: crackle of scattered sharp snaps 1900 Hz, 0.7 s long, strong

```js
pillar: () => { rumble(.7, .7, 200); noise(.6, { f: 220, slide: 3000, vol: .4, attack: .06 }); tone(52, .55, { slide: 58, vol: .4 }); crackle(.7, .6, 1900); }
```

**`summon`** · effects  
*Plays:* A boss calls helpers. Fixed feel. Perk cue for helper perks.  
*Original sound:* 0.9 s, level ×1.45  
- at 0 s: rough bright tone 110 Hz sliding up to 200, 0.9 s long, soft, swells in over 0.3 s, dulled above 700 Hz
- at 0 s: pure tone 165 Hz sliding up to 285, 0.9 s long, soft, swells in over 0.3 s
- at 0 s: band of air noise (around) 400 Hz sweeping up to 1800, 0.8 s long, soft, swells in over 0.4 s

```js
summon: () => { tone(110, .9, { type: 'sawtooth', slide: 90, vol: .2, lp: 700, attack: .3 }); tone(165, .9, { slide: 120, vol: .2, attack: .3 }); noise(.8, { type: 'bandpass', f: 400, slide: 1800, vol: .12, attack: .4 }); }
```

**`raise`** · ensemble  
*Plays:* The dead rise again as your ghost helper; a revival reward.  
*Original sound:* 1.18 s, level ×1.75  
- at 0 s: rough bright tone 110 Hz sliding up to 165, 1 s long, soft, swells in over 0.22 s, wobbling 6 times a second, dulled above 900 Hz, with echo
- at 0 s: band of air noise (around) 380 Hz sweeping up to 1900, 0.8 s long, soft, swells in over 0.3 s
- at 0 s: band of air noise (around) 2600 Hz sweeping down to 1200, 0.06 s long, soft
- at 0.06 s: pure tone 165 Hz sliding up to 247, 1 s long, soft, swells in over 0.22 s, wobbling 6 times a second, dulled above 900 Hz, with echo
- at 0.07 s: band of air noise (around) 2600 Hz sweeping down to 1200, 0.06 s long, soft
- at 0.12 s: pure tone 220 Hz sliding up to 330, 1 s long, soft, swells in over 0.22 s, wobbling 6 times a second, dulled above 900 Hz, with echo
- at 0.12 s: band of air noise (around) 2600 Hz sweeping down to 1200, 0.06 s long, soft
- at 0.18 s: pure tone 311 Hz sliding up to 466, 1 s long, faint, swells in over 0.22 s, wobbling 6 times a second, dulled above 900 Hz, with echo

```js
raise: () => { [110, 164.8, 220, 311].forEach((f, i) => tone(f, 1, { t: at(i * .06), type: i ? 'sine' : 'sawtooth', slide: f * .5, vib: 6, vol: .17 - i * .03, lp: 900, attack: .22, send: .5 })); noise(.8, { type: 'bandpass', f: 380, slide: 1900, q: 2.4, vol: .2, attack: .3 }); [0, .07, .12].forEach(d => noise(.06, { t: at(d), type: 'bandpass', f: 2600, slide: 1200, q: .8, vol: .16 })); }
```

**`suck`** · ensemble  
*Plays:* A monster leaps to bite and drinks (vampire, leech, priest's drain).  
*Original sound:* 0.3 s, level ×5.45  
- at 0 s: narrow whistling air (around) 900 Hz sweeping down to 400, 0.3 s long, medium
- at 0 s: pure tone 80 Hz sliding up to 110, 0.3 s long, medium

```js
suck: () => { noise(.3, { type: 'bandpass', f: 900, slide: 400, q: 3, vol: .24 }); tone(80, .3, { slide: 30, vol: .22 }); }
```

**`hurl`** · ensemble  
*Plays:* The Fallen Deity throws a thunderbolt.  
*Original sound:* 0.5 s, level ×1.42  
- at 0 s: crackle of scattered sharp snaps 2900 Hz, 0.5 s long, strong
- at 0 s: band of air noise (around) 300 Hz sweeping up to 3600, 0.45 s long, strong, swells in over 0.1 s
- at 0 s: rough bright tone 92 Hz sliding up to 282, 0.4 s long, soft, wobbling 46 times a second, dulled above 1800 Hz

```js
hurl: () => { crackle(.5, 1.2, 2900, { q: .4 }); noise(.45, { type: 'bandpass', f: 300, slide: 3600, q: .9, vol: .42, attack: .1 }); tone(92, .4, { type: 'sawtooth', slide: 190, vib: 46, vol: .2, lp: 1800 }); }
```

**`firebeam`** · ensemble  
*Plays:* The Drake's or a laser's great beam starts burning.  
*Original sound:* 1.3 s, level ×1.3  
- a synthetic throat, very large (size 0.6), medium, rattling growl at 27 Hz, an octave below mixed in 0.4, overdriven 3, echo 0.3. Syllables: at 0 s for 1.1 s "oh-ah" 74→58 Hz.
- at 0 s: band of air noise (around) 700 Hz sweeping up to 1500, 1.3 s long, strong, swells in over 0.05 s
- at 0 s: deep brown rumble 260 Hz, 1.3 s long, strong, swells in over 0.03 s
- at 0 s: crackle of scattered sharp snaps 1700 Hz, 1.2 s long, strong, swells in over 0.04 s

```js
firebeam: () => { noise(1.3, { type: 'bandpass', f: 700, slide: 1500, q: .6, vol: .5, attack: .05 }); rumble(1.3, .8, 260, { attack: .03 }); crackle(1.2, .6, 1700, { attack: .04 }); voice([[0, 1.1, 74, 58, 'o', 'a']], { size: .6, growl: 27, rattle: .7, sub: .4, drive: 3, vol: .3, send: .3 }); }
```

**`firehum`** · ensemble  
*Plays:* Repeats every 0.4 s while the beam burns.  
*Original sound:* 0.55 s, level ×0.9  
- at 0 s: band of air noise (around) 900 Hz sweeping down to 640, 0.55 s long, medium, swells in over 0.1 s
- at 0 s: deep brown rumble 220 Hz, 0.55 s long, strong, swells in over 0.08 s
- at 0 s: crackle of scattered sharp snaps 1900 Hz, 0.55 s long, strong, swells in over 0.06 s

```js
firehum: () => { noise(.55, { type: 'bandpass', f: 900, slide: 640, q: .5, vol: .34, attack: .1 }); rumble(.55, .5, 220, { attack: .08 }); crackle(.55, .5, 1900, { attack: .06 }); }
```

**`laser`** · ensemble  
*Plays:* Not played at the moment (kept for a beam attack).  
*Original sound:* 0.5 s  
- at 0 s: rough bright tone 98 Hz sliding up to 103, 0.5 s long, soft, swells in over 0.06 s, dulled above 900 Hz
- at 0 s: rough bright tone 392 Hz sliding down to 382, 0.5 s long, faint, swells in over 0.06 s, wobbling 22 times a second, dulled above 2600 Hz
- at 0 s: band of air noise (around) 1900 Hz sweeping down to 1500, 0.5 s long, soft, swells in over 0.06 s
- at 0 s: crackle of scattered sharp snaps 2600 Hz, 0.5 s long, medium, swells in over 0.05 s

```js
laser: () => { tone(98, .5, { type: 'sawtooth', slide: 5, vol: .13, lp: 900, attack: .06 }); tone(392, .5, { type: 'sawtooth', slide: -10, vol: .045, lp: 2600, attack: .06, vib: 22 }); noise(.5, { type: 'bandpass', f: 1900, slide: 1500, q: 1.6, vol: .15, attack: .06 }); crackle(.5, .3, 2600, { attack: .05 }); }
```

**`rain`** · ensemble  
*Plays:* The Drowned Dreamer's black rain starts.  
*Original sound:* 5.4 s  
- at 0 s: thin hiss (above) 2600 Hz sweeping down to 2000, 5.4 s long, soft, swells in over 0.7 s
- at 0 s: band of air noise (around) 900 Hz, 5.4 s long, soft, swells in over 0.6 s
- at 0 s: crackle of scattered sharp snaps 3600 Hz, 5 s long, medium, swells in over 0.8 s
- at 0 s: deep brown rumble 170 Hz, 1.8 s long, strong, swells in over 0.2 s

```js
rain: () => { noise(5.4, { type: 'highpass', f: 2600, slide: 2000, vol: .13, attack: .7 }); noise(5.4, { type: 'bandpass', f: 900, q: .6, vol: .12, attack: .6 }); crackle(5, .3, 3600, { attack: .8 }); rumble(1.8, .55, 170, { attack: .2 }); }
```

**`laugh`** · ensemble  
*Plays:* The Count puts out the light (Darkness).  
*Original sound:* 1.16 s  
- from 0 to 1.14 s: 6 quick bits of rough bright tone, each about 0.2 s, between 118 and 196 Hz, medium, dulled above 1150 Hz, with echo
- from 0 to 1.16 s: 6 quick bits of buzzy hollow tone, each about 0.22 s, between 59 and 98 Hz, soft, swells in over 0.03 s, dulled above 600 Hz
- from 0 to 1.03 s: 6 quick bits of band of air noise (around), each about 0.09 s, between 1500 and 1500 Hz, soft, with echo

```js
laugh: () => { [0, .2, .39, .57, .75, .94].forEach((d, i) => { const f = [196, 185, 170, 155, 140, 118][i]; tone(f, .2, { t: at(d), type: 'sawtooth', slide: -34, vol: .3, lp: 1150, attack: .025, send: .45 }); tone(f / 2, .22, { t: at(d), type: 'square', slide: -14, vol: .1, lp: 600, attack: .03 }); noise(.09, { t: at(d), type: 'bandpass', f: 1500, slide: 700, q: 1.4, vol: .16, send: .3 }); }); }
```

**`cackle`** · ensemble  
*Plays:* Jack the Reaper, imps and the butler laughing.  
*Original sound:* 0.66 s, level ×1.2  
- a synthetic throat, small or high (size 1.2), medium, rattling growl at 47 Hz, overdriven 2, echo 0.3. Syllables: at 0 s for 0.07 s "ee-ah" 330→270 Hz; at 0.11 s for 0.07 s "eh-ah" 308→254 Hz; at 0.21 s for 0.07 s "ee-ah" 286→238 Hz; at 0.32 s for 0.07 s "eh-ah" 264→222 Hz; at 0.42 s for 0.07 s "ee-ah" 242→206 Hz.

```js
cackle: () => voice([0, .11, .21, .32, .42].map((d, i) => [d, .075, 330 - i * 22, 270 - i * 16, i % 2 ? 'e' : 'i', 'a']), { size: 1.2, growl: 47, rattle: .5, drive: 2, vol: .34, send: .3 })
```

**`reaperCall`** · ensemble  
*Plays:* Death or the Shinigami calling their scythe or swords. Used high and low.  
*Original sound:* 1.36 s, level ×0.7  
- a synthetic throat, normal adult (size 1), medium, breath mixed in 2.4, vibrato 5 Hz, echo 0.9, soft hollow tone. Syllables: at 0 s for 0.7 s "oo-ee" 180→330 Hz; at 0.7 s for 0.5 s "ee-oo" 330→240 Hz.
- at 0 s: band of air noise (around) 700 Hz sweeping up to 2600, 0.9 s long, soft, swells in over 0.5 s

```js
reaperCall: () => { voice([[0, .7, 180, 330, 'u', 'i'], [.7, .5, 330, 240, 'i', 'u']], { size: 1, type: 'triangle', breath: 2.4, vib: 5, vibd: 50, vol: .24, send: .9 }); noise(.9, { type: 'bandpass', f: 700, slide: 2600, q: 2.6, vol: .16, attack: .5 }); }
```

**`rasp`** · ensemble  
*Plays:* Death's rasping breath; portal and whirl attacks.  
*Original sound:* 1.21 s  
- a synthetic throat, large (size 0.82), strong, rattling growl at 19 Hz, breath mixed in 2.6, an octave below mixed in 0.3, echo 0.6. Syllables: at 0 s for 0.45 s "ah-oh" 88→104 Hz; at 0.45 s for 0.6 s "oh-oo" 104→60 Hz.

```js
rasp: () => voice([[0, .45, 88, 104, 'a', 'o', .8], [.45, .6, 104, 60, 'o', 'u']], { size: .82, breath: 2.6, growl: 19, rattle: .7, sub: .3, jit: 50, vol: .4, send: .6 })
```

**`scythe`** · ensemble  
*Plays:* The scythe swung or thrown; whirl, cleaver and reap attacks.  
*Original sound:* 0.73 s, level ×2  
- at 0 s: band of air noise (around) 380 Hz sweeping up to 3600, 0.42 s long, strong, swells in over 0.12 s
- at 0 s: pure tone 92 Hz sliding down to 62, 0.36 s long, medium
- at 0.13 s: pure tone 1870 Hz, 0.6 s long, faint, with echo
- at 0.13 s: pure tone 2790 Hz, 0.52 s long, faint, with echo
- at 0.13 s: pure tone 4210 Hz, 0.44 s long, faint, with echo

```js
scythe: () => { noise(.42, { type: 'bandpass', f: 380, slide: 3600, q: 1.1, vol: .46, attack: .12 }); ring([1870, 2790, 4210], .6, .04, { t: at(.13), send: .3 }); tone(92, .36, { slide: -30, vol: .22 }); }
```

**`scytheWhirl`** · ensemble  
*Plays:* Repeats while a scythe, cleaver or whirl spins.  
*Original sound:* 0.58 s, level ×2.6  
- at 0 s: band of air noise (around) 520 Hz sweeping up to 2300, 0.18 s long, medium, swells in over 0.07 s
- at 0.08 s: pure tone 2480 Hz, 0.5 s long, faint, with echo
- at 0.08 s: pure tone 3710 Hz, 0.43 s long, faint, with echo
- at 0.15 s: band of air noise (around) 580 Hz sweeping up to 2300, 0.18 s long, medium, swells in over 0.07 s
- at 0.3 s: band of air noise (around) 640 Hz sweeping up to 2300, 0.18 s long, medium, swells in over 0.07 s

```js
scytheWhirl: () => { [0, .15, .3].forEach((d, i) => noise(.18, { t: at(d), type: 'bandpass', f: 520 + i * 60, slide: 2300, q: 1.4, vol: .34, attack: .07 })); ring([2480, 3710], .5, .018, { t: at(.08), send: .3 }); }
```

**`goldblade`** · ensemble  
*Plays:* The Baron's golden wave: sword raised and released.  
*Original sound:* 0.8 s, level ×1.6  
- at 0 s: 4 pure tones together at 880 Hz, 1320 Hz, 1760 Hz, 2640 Hz, longest 0.8 s, faint, with echo
- at 0 s: band of air noise (around) 1200 Hz sweeping up to 5200, 0.4 s long, soft, swells in over 0.12 s
- at 0 s: soft hollow tone 440 Hz sliding up to 880, 0.42 s long, soft, swells in over 0.06 s

```js
goldblade: () => { ring([880, 1320, 1760, 2640], .8, .045, { send: .35 }); noise(.4, { type: 'bandpass', f: 1200, slide: 5200, q: 1.6, vol: .16, attack: .12 }); tone(440, .42, { type: 'triangle', slide: 440, vol: .12, attack: .06 }); }
```

**`goldcut`** · ensemble  
*Plays:* Not played at the moment.  
*Original sound:* 0.95 s, level ×1.7  
- at 0 s: band of air noise (around) 700 Hz sweeping up to 6200, 0.42 s long, strong, swells in over 0.04 s
- from 0 to 0.95 s: 5 quick bits of pure tone, each about 0.64 s, between 98 and 3520 Hz, strong
- at 0.08 s: thin hiss (above) 5000 Hz, 0.2 s long, soft

```js
goldcut: () => { noise(.42, { type: 'bandpass', f: 700, slide: 6200, q: .9, vol: .42, attack: .04 }); ring([1174, 1760, 2349, 3520], .9, .05, { t: at(.05), send: .4 }); tone(98, .32, { slide: -46, vol: .5 }); noise(.2, { t: at(.08), type: 'highpass', f: 5000, vol: .16 }); }
```

**`shieldBounce`** · ensemble  
*Plays:* The Baron's shield thrown, bouncing and striking.  
*Original sound:* 0.34 s  
- at 0 s: soft hollow tone 310 Hz sliding down to 290, 0.34 s long, medium, with echo
- at 0 s: soft hollow tone 837 Hz sliding down to 817, 0.26 s long, soft, with echo
- at 0 s: soft hollow tone 1333 Hz sliding down to 1313, 0.18 s long, faint, with echo
- at 0 s: thin hiss (above) 3200 Hz, 0.05 s long, medium

```js
shieldBounce: () => { [1, 2.7, 4.3].forEach((m, i) => tone(310 * m, .34 - i * .08, { type: 'triangle', vol: .24 / (1 + i), slide: -20, send: .3 })); noise(.05, { type: 'highpass', f: 3200, vol: .3 }); }
```

**`clank`** · ensemble  
*Plays:* Armour and iron pots: Possessed Armour, the Baron's bash, a guard of a Frighter, the witch's cauldron.  
*Original sound:* 0.34 s, level ×2.6  
- at 0 s: 4 soft hollow tones together at 720 Hz, 1130 Hz, 1890 Hz, 2740 Hz, longest 0.34 s, faint
- at 0 s: muffled noise (below) 2400 Hz sweeping down to 500, 0.05 s long, strong
- at 0 s: pure tone 150 Hz sliding down to 90, 0.1 s long, medium

```js
clank: () => { ring([720, 1130, 1890, 2740], .34, .07, { type: 'triangle' }); noise(.05, { f: 2400, slide: 500, vol: .4 }); tone(150, .1, { slide: -60, vol: .26 }); }
```

**`creak`** · ensemble  
*Plays:* Old wood bending: stumps and roots, doll, jack in the box, spider and hand creeping. Played low and high.  
*Original sound:* 1 s, level ×5  
- from 0 to 0.94 s: 16 quick bits of rough bright tone, each about 0.07 s, between 133 and 275 Hz, faint, dulled above 900 Hz
- at 0 s: narrow whistling air (around) 420 Hz sweeping up to 900, 1 s long, soft, swells in over 0.3 s

```js
creak: () => { for (let k = 0; k < 16; k++) tone(150 + 60 * Math.sin(k * .7) + k * 6, .07, { t: at(k * .058), type: 'sawtooth', slide: 24, vol: .07, lp: 900 }); noise(1, { type: 'bandpass', f: 420, slide: 900, q: 6, vol: .16, attack: .3 }); }
```

**`skitter`** · ensemble  
*Plays:* Spiders, scarabs and the crawling hand running.  
*Original sound:* 0.13 s, level ×4  
- at 0 s: narrow whistling air (around) 1700 Hz, 0.02 s long, strong
- at 0.04 s: narrow whistling air (around) 2400 Hz, 0.02 s long, strong
- at 0.07 s: narrow whistling air (around) 1700 Hz, 0.02 s long, strong
- at 0.11 s: narrow whistling air (around) 2400 Hz, 0.02 s long, strong

```js
skitter: () => { for (let k = 0; k < 4; k++) noise(.018, { t: at(k * .036), type: 'bandpass', f: 1700 + k % 2 * 700, q: 3, vol: .4 }); }
```

**`wingbeat`** · ensemble  
*Plays:* Wings of flying Frighters (very quiet), a moth's dust, Jracula's flap.  
*Original sound:* 0.4 s  
- at 0 s: muffled noise (below) 420 Hz sweeping down to -240, 0.22 s long, strong, swells in over 0.06 s
- at 0 s: band of air noise (around) 3400 Hz sweeping down to -1800, 0.4 s long, soft, swells in over 0.1 s

```js
wingbeat: () => { noise(.22, { type: 'lowpass', f: 420, slide: -240, vol: .4, attack: .06 }); noise(.4, { type: 'bandpass', f: 3400, slide: -1800, q: .7, vol: .10, attack: .1 }); }
```

**`swoop`** · ensemble  
*Plays:* A flying thing diving; broom, ghost and crow passes.  
*Original sound:* 0.42 s, level ×1.67  
- at 0 s: band of air noise (around) 2300 Hz sweeping down to 520, 0.42 s long, medium, swells in over 0.1 s

```js
swoop: () => noise(.42, { type: 'bandpass', f: 2300, slide: 520, q: 1.6, vol: .24, attack: .1 })
```

**`dive`** · ensemble  
*Plays:* The Shinigami's rushing cuts and the witch's broom.  
*Original sound:* 0.34 s, level ×1.27  
- at 0 s: band of air noise (around) 5200 Hz sweeping down to 900, 0.34 s long, medium, swells in over 0.05 s
- at 0 s: pure tone 1500 Hz sliding down to 600, 0.32 s long, faint, swells in over 0.05 s

```js
dive: () => { noise(.34, { type: 'bandpass', f: 5200, slide: 900, q: 1.6, vol: .26, attack: .05 }); tone(1500, .32, { slide: -900, vol: .05, attack: .05 }); }
```

**`dreamer`** · ensemble  
*Plays:* The Drowned Dreamer's gaze darkening your mind.  
*Original sound:* 0.9 s  
- at 0 s: pure tone 58 Hz sliding up to 84, 0.9 s long, strong, swells in over 0.05 s
- at 0 s: rough bright tone 87 Hz sliding down to 65, 0.8 s long, soft, swells in over 0.06 s, dulled above 500 Hz
- at 0 s: band of air noise (around) 420 Hz sweeping down to 170, 0.7 s long, strong, swells in over 0.08 s
- at 0.16 s: pure tone 932 Hz, 0.6 s long, faint, with echo
- at 0.16 s: pure tone 1109 Hz, 0.52 s long, faint, with echo

```js
dreamer: () => { tone(58, .9, { slide: 26, vol: .6, attack: .05 }); tone(87, .8, { type: 'sawtooth', slide: -22, vol: .18, lp: 500, attack: .06 }); noise(.7, { type: 'bandpass', f: 420, slide: 170, q: 2.4, vol: .4, attack: .08 }); ring([932, 1109], .6, .035, { t: at(.16), send: .5 }); }
```

**`lob`** · effects  
*Plays:* Anything thrown in a high arc: rocks, bones, crockery, pumpkins, flasks, hat.  
*Original sound:* 0.24 s, level ×2.17  
- at 0 s: band of air noise (around) 280 Hz sweeping up to 1000, 0.24 s long, medium, swells in over 0.07 s
- at 0 s: rough bright tone 118 Hz sliding down to 96, 0.13 s long, soft, dulled above 480 Hz

```js
lob: () => { noise(.24, { type: 'bandpass', f: 280, slide: 1000, q: 1, vol: .34, attack: .07 }); tone(118, .13, { type: 'sawtooth', slide: -22, vol: .14, lp: 480 }); }
```

**`witchlaugh`** · ensemble · fixed pitch  
*Plays:* The witch cackling, often. Fixed pitch.  
*Original sound:* 1.14 s  
- a synthetic throat, small or high (size 1.22), strong, rattling growl at 39 Hz, breath mixed in 0.9, overdriven 1.7, echo 0.7. Syllables: at 0 s for 0.1 s "eh-ah" 400→300 Hz; at 0.15 s for 0.1 s "ee-ah" 378→284 Hz; at 0.29 s for 0.1 s "eh-ah" 356→268 Hz; at 0.42 s for 0.1 s "ee-ah" 334→252 Hz; at 0.54 s for 0.1 s "eh-ah" 312→236 Hz; at 0.65 s for 0.1 s "ee-ah" 290→220 Hz; at 0.76 s for 0.1 s "eh-ah" 268→204 Hz; at 0.88 s for 0.1 s "ee-ah" 246→188 Hz.

```js
witchlaugh: () => { voice([0, .15, .29, .42, .54, .65, .76, .88].map((d, i) => [d, .1, 400 - i * 22, 300 - i * 16, i % 2 ? 'i' : 'e', 'a']), { size: 1.22, growl: 39, rattle: .55, breath: .9, jit: 40, drive: 1.7, vol: .5, send: .7 }); }
```

**`acid`** · ensemble  
*Plays:* The witch pours acid; the puddle sizzles (repeats).  
*Original sound:* 0.9 s  
- at 0 s: band of air noise (around) 1800 Hz sweeping down to -700, 0.9 s long, medium, swells in over 0.05 s
- from 0.05 to 0.83 s: 8 quick bits of pure tone, each about 0.08 s, between 150 and 510 Hz, soft

```js
acid: () => { noise(.9, { type: 'bandpass', f: 1800, slide: -700, q: .9, vol: .24, attack: .05 }); for (let k = 0; k < 8; k++) tone(150 + 60 * ((k * 5) % 7), .08, { t: at(.05 + k * .1), slide: 130, vol: .1 }); }
```

**`hexed`** · ensemble  
*Plays:* A hex: somebody turns into a frog or back.  
*Original sound:* 0.5 s  
- at 0 s: soft hollow tone 520 Hz sliding up to 760, 0.2 s long, soft, wobbling 16 times a second, with echo
- at 0 s: band of air noise (around) 1500 Hz sweeping down to -900, 0.3 s long, soft, with echo
- at 0 s: pure tone 120 Hz sliding up to 180, 0.5 s long, soft, wobbling 9 times a second
- at 0.07 s: soft hollow tone 430 Hz sliding up to 670, 0.2 s long, soft, wobbling 16 times a second, with echo
- at 0.15 s: soft hollow tone 340 Hz sliding up to 580, 0.2 s long, soft, wobbling 16 times a second, with echo
- at 0.24 s: soft hollow tone 250 Hz sliding up to 490, 0.2 s long, soft, wobbling 16 times a second, with echo

```js
hexed: () => { [0, .07, .15, .24].forEach((d, i) => tone(520 - i * 90, .2, { t: at(d), type: 'triangle', slide: 240, vib: 16, vol: .16, send: .5 })); noise(.3, { type: 'bandpass', f: 1500, slide: -900, q: 2, vol: .2, send: .4 }); tone(120, .5, { slide: 60, vib: 9, vol: .18 }); }
```

**`ribbit`** · ensemble  
*Plays:* Frogs and toads.  
*Original sound:* 0.39 s  
- a synthetic throat, normal adult (size 1.1), strong, rattling growl at 62 Hz, overdriven 1.6. Syllables: at 0 s for 0.1 s "oh-ah" 150→230 Hz.
- a synthetic throat, normal adult (size 1.1), strong, rattling growl at 62 Hz, overdriven 1.6. Syllables: at 0.13 s for 0.1 s "oh-ah" 150→230 Hz.

```js
ribbit: () => { for (const d of [0, .13]) voice([[d, .1, 150, 230, 'o', 'a']], { size: 1.1, growl: 62, rattle: .7, drive: 1.6, vol: .5 }); }
```

**`ghost`** · ensemble  
*Plays:* A ghost swooping at you.  
*Original sound:* 0.75 s, level ×1.09  
- at 0 s: pure tone 620 Hz sliding down to 384, 0.75 s long, soft, swells in over 0.16 s, wobbling 6 times a second, with echo
- at 0 s: pure tone 934 Hz sliding down to 579, 0.75 s long, faint, swells in over 0.16 s, wobbling 6 times a second, with echo
- at 0 s: narrow whistling air (around) 1100 Hz sweeping down to 500, 0.55 s long, soft, swells in over 0.15 s

```js
ghost: () => { [620, 934].forEach((f, i) => tone(f, .75, { slide: -f * .38, vib: 6, vol: .12 - i * .05, attack: .16, send: .5 })); noise(.55, { type: 'bandpass', f: 1100, slide: 500, q: 3, vol: .12, attack: .15 }); }
```

**`ghostBlade`** · ensemble  
*Plays:* A Spectral Soldier's sword.  
*Original sound:* 0.55 s, level ×2.2  
- at 0 s: band of air noise (around) 800 Hz sweeping up to 3800, 0.26 s long, medium, swells in over 0.05 s, with echo
- at 0.05 s: pure tone 1480 Hz, 0.5 s long, faint, with echo
- at 0.05 s: pure tone 2217 Hz, 0.43 s long, faint, with echo

```js
ghostBlade: () => { noise(.26, { type: 'bandpass', f: 800, slide: 3800, q: 2, vol: .3, attack: .05, send: .3 }); ring([1480, 2217], .5, .028, { t: at(.05), send: .45 }); }
```

**`wail`** · ensemble  
*Plays:* Ghostly Frighters crying (ghost, onryo, choir, angels, lantern, priest).  
*Original sound:* 1.36 s, level ×0.45  
- a synthetic throat, normal adult (size 1.1), medium, breath mixed in 0.9, vibrato 6 Hz, echo 0.9, soft hollow tone. Syllables: at 0 s for 0.5 s "oo-oh" 340→520 Hz; at 0.5 s for 0.7 s "oh-oo" 520→280 Hz.

```js
wail: () => voice([[0, .5, 340, 520, 'u', 'o'], [.5, .7, 520, 280, 'o', 'u']], { size: 1.1, type: 'triangle', breath: .9, vib: 6, vibd: 60, vol: .36, send: .9 })
```

**`woodSwing`** · ensemble  
*Plays:* The Possessed Doll's wooden fist.  
*Original sound:* 0.24 s, level ×2.4  
- at 0 s: band of air noise (around) 340 Hz sweeping up to 1050, 0.24 s long, medium, swells in over 0.06 s
- at 0 s: soft hollow tone 250 Hz sliding down to 180, 0.05 s long, soft
- at 0.07 s: soft hollow tone 250 Hz sliding down to 180, 0.05 s long, soft

```js
woodSwing: () => { noise(.24, { type: 'bandpass', f: 340, slide: 1050, q: 1.3, vol: .32, attack: .06 }); [0, .07].forEach(d => tone(250, .05, { t: at(d), type: 'triangle', slide: -70, vol: .16 })); }
```

**`clack`** · ensemble  
*Plays:* Wooden doll parts knocking: steps, jaw, arms returning.  
*Original sound:* 0.09 s, level ×2.6  
- at 0 s: narrow whistling air (around) 1250 Hz, 0.03 s long, strong
- at 0 s: soft hollow tone 410 Hz sliding down to 250, 0.05 s long, medium
- at 0.06 s: narrow whistling air (around) 900 Hz, 0.03 s long, strong

```js
clack: () => { noise(.03, { type: 'bandpass', f: 1250, q: 3, vol: .6 }); tone(410, .05, { type: 'triangle', slide: -160, vol: .34 }); noise(.03, { t: at(.06), type: 'bandpass', f: 900, q: 3, vol: .4 }); }
```

**`dolllaugh`** · ensemble · fixed pitch  
*Plays:* The Possessed Doll laughing. Fixed pitch.  
*Original sound:* 1.63 s, level ×1  
- a synthetic throat, normal adult (size 0.92), strong, rattling growl at 21 Hz, breath mixed in 0.5, an octave below mixed in 0.3, overdriven 1.8, echo 0.5. Syllables: at 0 s for 0.17 s "ah" 176→138 Hz; at 0.24 s for 0.17 s "ah" 171→132 Hz; at 0.47 s for 0.17 s "ah" 166→126 Hz; at 0.69 s for 0.17 s "ah" 161→120 Hz; at 0.9 s for 0.17 s "ah" 156→114 Hz; at 1.1 s for 0.17 s "ah" 151→108 Hz; at 1.3 s for 0.17 s "ah" 146→102 Hz.
- from 0 to 1.28 s: 7 quick bits of narrow whistling air (around), each about 0.02 s, between 1300 and 1300 Hz, strong

```js
dolllaugh: () => { voice([0, .24, .47, .69, .9, 1.1, 1.3].map((d, i) => [d, .17, 176 - i * 5, 138 - i * 6, 'a', 'a']), { size: .92, growl: 21, rattle: .55, breath: .5, sub: .3, drive: 1.8, jit: 30, vol: .55, send: .5 }); for (let k = 0; k < 7; k++) noise(.02, { t: at(k * .21), type: 'bandpass', f: 1300, q: 3, vol: .4 }); }
```

**`clownlaugh`** · ensemble  
*Plays:* Creepy Clown.  
*Original sound:* 0.9 s, level ×1.1  
- a synthetic throat, normal adult (size 1), strong, rattling growl at 26 Hz, breath mixed in 0.7, echo 0.4. Syllables: at 0 s for 0.1 s "ah" 250→210 Hz; at 0.13 s for 0.1 s "ah-oh" 266→220 Hz; at 0.25 s for 0.1 s "ah" 282→230 Hz; at 0.37 s for 0.1 s "ah-oh" 298→240 Hz; at 0.5 s for 0.1 s "ah" 314→250 Hz; at 0.64 s for 0.1 s "ah-oh" 330→260 Hz.

```js
clownlaugh: () => { voice([0, .13, .25, .37, .5, .64].map((d, i) => [d, .1, 250 + i * 16, 210 + i * 10, 'a', i % 2 ? 'o' : 'a']), { size: 1.0, growl: 26, rattle: .3, breath: .7, vol: .4, send: .4 }); }
```

**`clownmad`** · ensemble  
*Plays:* The clown going mad, jack in the box, giant puppet.  
*Original sound:* 0.84 s, level ×1.1  
- a synthetic throat, large (size 0.8), strong, rattling growl at 41 Hz, breath mixed in 1.2, an octave below mixed in 0.4, overdriven 3, echo 0.4. Syllables: at 0 s for 0.18 s "oh-ee" 210→520 Hz; at 0.18 s for 0.5 s "ah" 520→150 Hz.
- at 0 s: band of air noise (around) 900 Hz sweeping up to 3600, 0.3 s long, medium, swells in over 0.05 s

```js
clownmad: () => { voice([[0, .18, 210, 520, 'o', 'i'], [.18, .5, 520, 150, 'a', 'a']], { size: .8, growl: 41, rattle: .85, sub: .4, breath: 1.2, drive: 3, jit: 80, vol: .5, send: .4 }); noise(.3, { type: 'bandpass', f: 900, slide: 3600, q: 1.4, vol: .26, attack: .05 }); }
```

**`giggle`** · ensemble  
*Plays:* Monkeys, jester and the helper monkey.  
*Original sound:* 0.95 s, level ×1.1  
- a synthetic throat, small or high (size 1.12), strong, rattling growl at 36 Hz, breath mixed in 0.9, echo 0.25. Syllables: at 0 s for 0.09 s "eh-ee" 250→210 Hz; at 0.13 s for 0.09 s "ee" 290→222 Hz; at 0.26 s for 0.09 s "eh-ee" 278→234 Hz; at 0.4 s for 0.09 s "ee" 318→246 Hz; at 0.56 s for 0.09 s "eh-ee" 306→258 Hz; at 0.7 s for 0.09 s "ee" 346→270 Hz.

```js
giggle: () => voice([0, .13, .26, .4, .56, .7].map((d, i) => [d, .09, 250 + 26 * (i % 2) + 14 * i, 210 + 12 * i, i % 2 ? 'i' : 'e', 'i']), { size: 1.12, breath: .9, growl: 36, rattle: .3, vol: .42, send: .25 })
```

**`jingle`** · ensemble  
*Plays:* Jester's bells as it throws knives.  
*Original sound:* 0.36 s, level ×2.4  
- from 0 to 0.36 s: 8 quick bits of pure tone, each about 0.13 s, between 3300 and 6000 Hz, faint

```js
jingle: () => { [0, .06, .13, .22].forEach((d, i) => ring([3300 + 420 * (i % 3), 5100 + 300 * i], .14, .04, { t: at(d), type: 'sine' })); }
```

**`boing`** · ensemble  
*Plays:* Jack in the Box springing open.  
*Original sound:* 0.61 s, level ×1.3  
- a synthetic throat, normal adult (size 1.1), medium, rattling growl at 57 Hz, breath mixed in 1.2, overdriven 2.4, echo 0.3. Syllables: at 0.05 s for 0.4 s "ah-ee" 300→640 Hz.
- from 0 to 0.47 s: 5 quick bits of soft hollow tone, each about 0.13 s, between 190 and 350 Hz, medium
- at 0 s: thin hiss (above) 2400 Hz, 0.06 s long, medium

```js
boing: () => { [0, .1, .19, .27, .34].forEach((d, i) => tone(190 + 40 * i, .13, { t: at(d), type: 'triangle'
```

**`boxhop`** · ensemble  
*Plays:* The box hopping along.  
*Original sound:* 0.11 s, level ×2.2  
- at 0 s: band of air noise (around) 760 Hz, 0.05 s long, strong
- at 0 s: soft hollow tone 168 Hz sliding down to 88, 0.09 s long, strong
- at 0.07 s: band of air noise (around) 1500 Hz, 0.04 s long, medium

```js
boxhop: () => { noise(.05, { type: 'bandpass', f: 760, q: 1.6, vol: .5 }); tone(168, .09, { type: 'triangle', slide: -80, vol: .4 }); noise(.04, { t: at(.07), type: 'bandpass', f: 1500, q: 2, vol: .3 }); }
```


## 19. Frighter minions: their blows

**`fist`** · effects  
*Plays:* Zombie, thrall, bloated corpse swipes; the Monster's and Doll's thumps; footfalls of crawling giants.  
*Original sound:* 0.32 s, level ×2.72  
- at 0 s: band of air noise (around) 280 Hz sweeping up to 950, 0.2 s long, medium, swells in over 0.04 s
- at 0 s: rough bright tone 86 Hz sliding down to 70, 0.32 s long, soft, swells in over 0.03 s, wobbling 13 times a second, dulled above 430 Hz

```js
fist: () => { noise(.2, { type: 'bandpass', f: 280, slide: 950, q: 1, vol: .32, attack: .04 }); tone(86, .32, { type: 'sawtooth', slide: -16, vib: 13, vol: .14, lp: 430, attack: .03 }); }
```

**`wrap`** · ensemble  
*Plays:* Mummy, farmer and stump swipes.  
*Original sound:* 0.22 s, level ×2.29  
- at 0 s: band of air noise (around) 1200 Hz sweeping up to 2700, 0.17 s long, soft, swells in over 0.04 s
- at 0 s: band of air noise (around) 300 Hz sweeping up to 620, 0.22 s long, medium, swells in over 0.05 s

```js
wrap: () => { noise(.17, { type: 'bandpass', f: 1200, slide: 2700, q: .8, vol: .15, attack: .04 }); noise(.22, { type: 'bandpass', f: 300, slide: 620, q: 1, vol: .24, attack: .05 }); }
```

**`rusty`** · ensemble  
*Plays:* Skeleton's and pirate's rusty blades.  
*Original sound:* 0.21 s, level ×1.75  
- at 0 s: band of air noise (around) 700 Hz sweeping up to 4200, 0.17 s long, medium, swells in over 0.03 s
- at 0 s: buzzy hollow tone 900 Hz, 0.03 s long, faint, dulled above 3000 Hz
- at 0.04 s: buzzy hollow tone 1240 Hz, 0.03 s long, faint, dulled above 3000 Hz
- at 0.05 s: soft hollow tone 2050 Hz, 0.16 s long, faint
- at 0.05 s: soft hollow tone 2870 Hz, 0.14 s long, faint
- at 0.05 s: soft hollow tone 3990 Hz, 0.12 s long, faint
- at 0.08 s: buzzy hollow tone 760 Hz, 0.03 s long, faint, dulled above 3000 Hz

```js
rusty: () => { noise(.17, { type: 'bandpass', f: 700, slide: 4200, q: 1.3, vol: .28, attack: .03 }); ring([2050, 2870, 3990], .16, .024, { t: at(.05), type: 'triangle' }); [0, .045, .08].forEach((d, i) => tone([900, 1240, 760][i], .025, { t: at(d), type: 'square', vol: .05, lp: 3000 })); }
```

**`slash`** · effects  
*Plays:* Scarecrow Stalker's claw, fallen angels' swords, angel companions.  
*Original sound:* 0.47 s, level ×1.27  
- at 0 s: band of air noise (around) 900 Hz sweeping up to 6500, 0.23 s long, medium, swells in over 0.04 s
- at 0.05 s: thin hiss (above) 5200 Hz, 0.15 s long, soft
- at 0.05 s: pure tone 3100 Hz, 0.42 s long, faint
- at 0.05 s: pure tone 4370 Hz, 0.37 s long, faint
- at 0.05 s: pure tone 5900 Hz, 0.31 s long, faint

```js
slash: () => { noise(.23, { type: 'bandpass', f: 900, slide: 6500, q: 1.1, vol: .34, attack: .04 }); noise(.15, { t: at(.05), type: 'highpass', f: 5200, vol: .12 }); ring([3100, 4370, 5900], .42, .032, { t: at(.05) }); }
```

**`slashBig`** · effects  
*Plays:* Very large blades: Baron, Jack, dashing claws, air spikes that drive someone down.  
*Original sound:* 0.69 s, level ×1.38  
- at 0 s: band of air noise (around) 480 Hz sweeping up to 5200, 0.34 s long, strong, swells in over 0.06 s
- from 0 to 0.69 s: 5 quick bits of pure tone, each about 0.43 s, between 120 and 6100 Hz, soft
- at 0.1 s: thin hiss (above) 4300 Hz, 0.16 s long, soft

```js
slashBig: () => { noise(.34, { type: 'bandpass', f: 480, slide: 5200, q: .9, vol: .42, attack: .06 }); noise(.16, { t: at(.1), type: 'highpass', f: 4300, vol: .14 }); ring([2200, 3150, 4700, 6100], .6, .036, { t: at(.09), send: .2 }); tone(120, .2, { slide: -60, vol: .2 }); }
```

**`katana`** · ensemble  
*Plays:* The Shinigami's twin blades.  
*Original sound:* 0.73 s, level ×2  
- at 0 s: band of air noise (around) 1500 Hz sweeping up to 8200, 0.17 s long, medium, swells in over 0.03 s
- at 0.03 s: pure tone 4186 Hz, 0.7 s long, faint, with echo
- at 0.03 s: pure tone 5920 Hz, 0.61 s long, faint, with echo

```js
katana: () => { noise(.17, { type: 'bandpass', f: 1500, slide: 8200, q: 1.7, vol: .34, attack: .03 }); ring([4186, 5920], .7, .026, { t: at(.03), send: .35 }); }
```

**`tentacle`** · ensemble  
*Plays:* Mutant and Drowned Dreamer arms.  
*Original sound:* 0.22 s, level ×2.62  
- at 0 s: muffled noise (below) 750 Hz sweeping down to 180, 0.2 s long, medium
- at 0 s: pure tone 185 Hz sliding down to 70, 0.22 s long, medium, wobbling 19 times a second
- at 0.06 s: narrow whistling air (around) 1900 Hz sweeping down to 600, 0.1 s long, medium

```js
tentacle: () => { noise(.2, { f: 750, slide: 180, q: 5, vol: .3 }); tone(185, .22, { slide: -115, vib: 19, vol: .22 }); noise(.1, { t: at(.06), type: 'bandpass', f: 1900, slide: 600, q: 3, vol: .24 }); }
```

**`wetClaw`** · ensemble  
*Plays:* Swamp Lurkers.  
*Original sound:* 0.2 s, level ×2.5  
- at 0 s: band of air noise (around) 500 Hz sweeping up to 1900, 0.2 s long, medium, swells in over 0.04 s
- at 0.05 s: muffled noise (below) 900 Hz sweeping down to 260, 0.15 s long, medium

```js
wetClaw: () => { noise(.2, { type: 'bandpass', f: 500, slide: 1900, q: 1, vol: .32, attack: .04 }); noise(.15, { t: at(.05), f: 900, slide: 260, q: 6, vol: .24 }); }
```

**`coldClaw`** · ensemble  
*Plays:* Crawling Child, Onryo, Lantern Ghost nails.  
*Original sound:* 0.26 s, level ×2.4  
- at 0 s: band of air noise (around) 1500 Hz sweeping up to 4300, 0.15 s long, medium, swells in over 0.03 s, with a little echo
- at 0 s: pure tone 620 Hz sliding down to 380, 0.26 s long, faint, wobbling 8 times a second, with echo
- at 0.04 s: band of air noise (around) 1500 Hz sweeping up to 4300, 0.15 s long, medium, swells in over 0.03 s, with a little echo

```js
coldClaw: () => { [0, .04].forEach(d => noise(.15, { t: at(d), type: 'bandpass', f: 1500, slide: 4300, q: 2.4, vol: .24, attack: .03, send: .25 })); tone(620, .26, { slide: -240, vib: 8, vol: .07, send: .4 }); }
```

**`bite`** · ensemble  
*Plays:* Magma Crawler, toad, jack in the box snapping.  
*Original sound:* 0.16 s, level ×2.89  
- at 0 s: band of air noise (around) 1700 Hz, 0.04 s long, strong
- at 0 s: rough bright tone 230 Hz sliding down to 120, 0.16 s long, soft, wobbling 32 times a second, dulled above 1000 Hz
- at 0.05 s: band of air noise (around) 1200 Hz, 0.03 s long, medium

```js
bite: () => { noise(.035, { type: 'bandpass', f: 1700, q: 1.6, vol: .42 }); noise(.03, { t: at(.05), type: 'bandpass', f: 1200, q: 1.6, vol: .34 }); tone(230, .16, { type: 'sawtooth', slide: -110, vib: 32, vol: .16, lp: 1000 }); }
```

**`bark`** · ensemble  
*Plays:* Hellhound; wolf and dog perks. Perk cue.  
*Original sound:* 0.25 s, level ×2.23  
- at 0 s: rough bright tone 340 Hz sliding down to 190, 0.1 s long, medium, dulled above 1500 Hz
- at 0 s: band of air noise (around) 950 Hz, 0.07 s long, medium
- at 0.15 s: rough bright tone 340 Hz sliding down to 190, 0.1 s long, medium, dulled above 1500 Hz
- at 0.15 s: band of air noise (around) 950 Hz, 0.07 s long, medium

```js
bark: () => [0, .15].forEach(d => { tone(340, .1, { t: at(d), type: 'sawtooth', slide: -150, vol: .26, lp: 1500 }); noise(.07, { t: at(d), type: 'bandpass', f: 950, q: 1.2, vol: .22 }); })
```

**`bow`** · ensemble  
*Plays:* Skeleton and Fallen Archer shooting.  
*Original sound:* 0.3 s, level ×4.36  
- at 0 s: soft hollow tone 158 Hz sliding down to 146, 0.3 s long, medium, wobbling 24 times a second
- at 0 s: soft hollow tone 316 Hz sliding down to 296, 0.16 s long, soft, wobbling 24 times a second
- at 0.02 s: band of air noise (around) 3200 Hz sweeping down to 1500, 0.2 s long, soft

```js
bow: () => { tone(158, .3, { type: 'triangle', slide: -12, vib: 24, vol: .26 }); tone(316, .16, { type: 'triangle', slide: -20, vib: 24, vol: .1 }); noise(.2, { t: at(.02), type: 'bandpass', f: 3200, slide: 1500, q: 1.2, vol: .13 }); }
```

**`pistol`** · ensemble  
*Plays:* Pirate Gunner's shot.  
*Original sound:* 0.46 s, level ×1.8  
- at 0 s: muffled noise (below) 8200 Hz sweeping down to 1500, 0.05 s long, strong
- at 0 s: muffled noise (below) 1500 Hz sweeping down to 130, 0.3 s long, strong
- at 0 s: pure tone 118 Hz sliding down to 42, 0.17 s long, strong
- at 0.06 s: muffled noise (below) 620 Hz sweeping down to 150, 0.4 s long, soft, with echo

```js
pistol: () => { noise(.05, { f: 8200, slide: 1500, vol: .5 }); noise(.3, { f: 1500, slide: 130, vol: .42 }); tone(118, .17, { slide: -76, vol: .42 }); noise(.4, { t: at(.06), f: 620, slide: 150, vol: .1, send: .35 }); }
```

**`flintlock`** · ensemble  
*Plays:* He cocks and reloads.  
*Original sound:* 0.17 s, level ×2.4  
- at 0 s: band of air noise (around) 2500 Hz, 0.03 s long, strong
- at 0 s: buzzy hollow tone 330 Hz, 0.03 s long, soft, dulled above 1700 Hz
- at 0.12 s: band of air noise (around) 1500 Hz, 0.05 s long, medium

```js
flintlock: () => { noise(.03, { type: 'bandpass', f: 2500, q: 2.6, vol: .5 }); tone(330, .03, { type: 'square', vol: .12, lp: 1700 }); noise(.05, { t: at(.12), type: 'bandpass', f: 1500, q: 2, vol: .26 }); }
```

**`spit`** · ensemble  
*Plays:* Web and abyss shots, ink archers.  
*Original sound:* 0.4 s, level ×3.47  
- at 0 s: muffled noise (below) 620 Hz sweeping up to 1500, 0.26 s long, medium, swells in over 0.05 s
- from 0 to 0.4 s: 5 quick bits of pure tone, each about 0.15 s, between 74 and 465 Hz, medium

```js
spit: () => { noise(.26, { f: 620, slide: 1500, q: 6, vol: .26, attack: .05 }); [0, .07, .13, .2].forEach((d, i) => tone(210 + i * 85, .09, { t: at(d), slide: 190, vol: .13 })); tone(74, .4, { slide: 36, vib: 11, vol: .24, attack: .05 }); }
```

**`soul`** · ensemble  
*Plays:* Cursed lights and orbs cast; demon perks. Perk cue.  
*Original sound:* 0.55 s, level ×1.47  
- at 0 s: pure tone 420 Hz sliding up to 798, 0.55 s long, soft, swells in over 0.05 s, wobbling 7 times a second, with echo
- at 0 s: pure tone 633 Hz sliding up to 1203, 0.55 s long, soft, swells in over 0.05 s, wobbling 7 times a second, with echo
- at 0 s: band of air noise (around) 1300 Hz sweeping up to 2600, 0.4 s long, soft, swells in over 0.14 s

```js
soul: () => { [420, 633].forEach((f, i) => tone(f, .55, { slide: f * .9, vib: 7, vol: .17 - i * .06, attack: .05, send: .4 })); noise(.4, { type: 'bandpass', f: 1300, slide: 2600, q: 2, vol: .1, attack: .14 }); }
```

**`squelch`** · ensemble  
*Plays:* Wet landings and blobs: slimes hopping, frog tongue, ink splats, the swamp.  
*Original sound:* 0.17 s, level ×1.2  
- at 0 s: muffled noise (below) 620 Hz sweeping down to 160, 0.1 s long, strong
- at 0 s: pure tone 150 Hz sliding down to 80, 0.14 s long, medium, wobbling 18 times a second
- at 0.05 s: narrow whistling air (around) 380 Hz sweeping up to 900, 0.12 s long, medium

```js
squelch: () => { noise(.1, { f: 620, slide: 160, q: 5, vol: .42 }); noise(.12, { t: at(.05), type: 'bandpass', f: 380, slide: 900, q: 4, vol: .3 }); tone(150, .14, { slide: -70, vib: 18, vol: .24 }); }
```

**`whip`** · ensemble  
*Plays:* A mummy's bandage shooting out.  
*Original sound:* 0.2 s, level ×0.95  
- at 0 s: band of air noise (around) 800 Hz sweeping up to 4600, 0.18 s long, medium, swells in over 0.08 s
- at 0.17 s: thin hiss (above) 2800 Hz, 0.03 s long, medium

```js
whip: () => { noise(.18, { type: 'bandpass', f: 800, slide: 4600, q: 2, vol: .3, attack: .08 }); noise(.03, { t: at(.17), type: 'highpass', f: 2800, vol: .34 }); }
```

**`shriek`** · ensemble  
*Plays:* Flying Horror, moth, gargoyle and broods screeching.  
*Original sound:* 0.6 s, level ×2.6  
- a synthetic throat, small or high (size 1.24), medium, rattling growl at 51 Hz, breath mixed in 0.9, echo 0.3. Syllables: at 0 s for 0.14 s "ee-ah" 420→700 Hz; at 0.14 s for 0.3 s "ah-oo" 700→360 Hz.
- at 0.05 s: muffled noise (below) 800 Hz sweeping down to 200, 0.24 s long, medium

```js
shriek: () => { voice([[0, .14, 420, 700, 'i', 'a'], [.14, .3, 700, 360, 'a', 'u']], { size: 1.24, growl: 51, rattle: .75, breath: .9, jit: 90, vol: .26, send: .3 }); noise(.24, { t: at(.05), f: 800, slide: 200, q: 5, vol: .22 }); }
```


## 20. Frighter minions: their voices (when they attack or die)

**`groan`** · effects  
*Plays:* Zombies (also bosses, lower).  
*Original sound:* 1.06 s, level ×1.5  
- a synthetic throat, normal adult (size 0.92), strong, rattling growl at 23 Hz, breath mixed in 0.8, echo 0.2. Syllables: at 0 s for 0.3 s "mm-oh" 78→96 Hz; at 0.3 s for 0.6 s "oh-uh" 96→62 Hz.

```js
groan: () => voice([[0, .3, 78, 96, 'm', 'o', .8], [.3, .6, 96, 62, 'o', 'y']], { size: .92, growl: 23, rattle: .6, breath: .8, jit: 90, vol: .4, send: .2 })
```

**`moan`** · ensemble  
*Plays:* Bandage mummy and Pharaohs.  
*Original sound:* 1.26 s, level ×0.8  
- a synthetic throat, normal adult (size 0.9), medium, breath mixed in 1.8, vibrato 4 Hz, echo 0.5. Syllables: at 0 s for 0.5 s "oo-oh" 104→122 Hz; at 0.5 s for 0.6 s "oh-oo" 122→84 Hz.

```js
moan: () => voice([[0, .5, 104, 122, 'u', 'o'], [.5, .6, 122, 84, 'o', 'u']], { size: .9, breath: 1.8, vib: 4, vibd: 50, vol: .36, send: .5 })
```

**`mummyCall`** · ensemble  
*Plays:* Mummy.  
*Before Codex:* this was not a separate sound. The game played `moan` here, so it must sound the same as `moan`.

**`rattle`** · ensemble  
*Plays:* Skeletons.  
*Original sound:* 0.38 s, level ×2.6  
- from 0 to 0.38 s: 8 quick bits of soft hollow tone, each about 0.03 s, between 362 and 639 Hz, soft
- from 0.01 to 0.38 s: 8 quick bits of narrow whistling air (around), each about 0.02 s, between 1658 and 2363 Hz, strong

```js
rattle: () => { for (let k = 0; k < 8; k++) { noise(.024, { t: at(k * .05 + rnd(0, .02)), type: 'bandpass', f: rnd(1200, 2900), q: 3, vol: .5 }); tone(rnd(300, 640), .03, { t: at(k * .05), type: 'triangle', slide: -120, vol: .12 }); } }
```

**`snarl`** · ensemble  
*Plays:* Werewolves; dash-pounce start.  
*Original sound:* 0.72 s, level ×0.75  
- a synthetic throat, large (size 0.84), strong, rattling growl at 36 Hz, breath mixed in 1.1, overdriven 2.6. Syllables: at 0 s for 0.16 s "eh-ah" 120→170 Hz; at 0.16 s for 0.4 s "ah-oh" 170→92 Hz.

```js
snarl: () => voice([[0, .16, 120, 170, 'e', 'a'], [.16, .4, 170, 92, 'a', 'o']], { size: .84, growl: 36, rattle: .85, breath: 1.1, drive: 2.6, jit: 60, vol: .4 })
```

**`hiss`** · ensemble  
*Plays:* Vampires, spiders, magma, Jorogumo.  
*Original sound:* 0.66 s, level ×1.3  
- a synthetic throat, normal adult (size 1), soft, breath mixed in 3, echo 0.3. Syllables: at 0 s for 0.5 s "ee-ah" 210→130 Hz.
- at 0 s: band of air noise (around) 4300 Hz sweeping down to 2600, 0.62 s long, medium, swells in over 0.06 s, with a little echo

```js
hiss: () => { noise(.62, { type: 'bandpass', f: 4300, slide: 2600, q: 1.3, vol: .3, attack: .06, send: .2 }); voice([[0, .5, 210, 130, 'i', 'a', .7]], { breath: 3, vol: .16, send: .3 }); }
```

**`choke`** · ensemble  
*Plays:* Thralls, stalker, crawling child, farmer.  
*Original sound:* 0.6 s, level ×1  
- a synthetic throat, normal adult (size 0.95), strong, rattling growl at 33 Hz, breath mixed in 0.6, overdriven 1.6. Syllables: at 0 s for 0.1 s "uh-ah" 190→230 Hz; at 0.1 s for 0.34 s "ah-oh" 226→88 Hz.

```js
choke: () => voice([[0, .1, 190, 230, 'y', 'a'], [.1, .34, 226, 88, 'a', 'o']], { size: .95, growl: 33, rattle: .5, breath: .6, drive: 1.6, vol: .4 })
```

**`gurgle`** · ensemble  
*Plays:* Slimes, leeches, mutant, corpses, octopus.  
*Original sound:* 0.9 s, level ×1.5  
- a synthetic throat, large (size 0.78), strong, rattling growl at 17 Hz, an octave below mixed in 0.4, echo 0.2. Syllables: at 0 s for 0.2 s "oh-oo" 90→70 Hz; at 0.22 s for 0.2 s "oo-ah" 84→110 Hz; at 0.44 s for 0.3 s "ah-mm" 100→54 Hz.
- from 0 to 0.51 s: 5 quick bits of pure tone, each about 0.07 s, between 255 and 353 Hz, faint

```js
gurgle: () => { voice([[0, .2, 90, 70, 'o', 'u'], [.22, .2, 84, 110, 'u', 'a'], [.44, .3, 100, 54, 'a', 'm']], { size: .78, growl: 17, rattle: .95, sub: .4, jit: 90, vol: .44, send: .2 }); for (let k = 0; k < 5; k++) tone(rnd(160, 380), .07, { t: at(k * .11), slide: 200, vol: .09 }); }
```

**`caw`** · ensemble  
*Plays:* Carrion Crow before diving.  
*Original sound:* 0.7 s, level ×0.5  
- a synthetic throat, small or high (size 1.3), medium, rattling growl at 74 Hz, breath mixed in 1.4, overdriven 3.4, echo 0.35. Syllables: at 0 s for 0.2 s "ah" 430→330 Hz; at 0.3 s for 0.24 s "ah-oh" 450→290 Hz.
- at 0.01 s: band of air noise (around) 1900 Hz sweeping down to 1300, 0.16 s long, soft
- at 0.31 s: band of air noise (around) 1900 Hz sweeping down to 1300, 0.16 s long, soft

```js
caw: () => { voice([[0, .2, 430, 330, 'a', 'a'], [.3, .24, 450, 290, 'a', 'o']], { size: 1.3, growl: 74, rattle: .95, breath: 1.4, drive: 3.4, jit: 70, vol: .3, send: .35 }); for (const d of [0, .3]) noise(.16, { t: at(d + .01), type: 'bandpass', f: 1900, slide: 1300, q: 1.6, vol: .16 }); }
```

**`avast`** · ensemble  
*Plays:* Drowned Pirates and Pirate Gunners.  
*Original sound:* 0.84 s  
- a synthetic throat, normal adult (size 0.88), strong, rattling growl at 27 Hz, breath mixed in 0.8, overdriven 2, echo 0.2. Syllables: at 0 s for 0.16 s "ah-uh" 104→134 Hz; at 0.18 s for 0.5 s "ah-eh" 134→78 Hz.

```js
avast: () => voice([[0, .16, 104, 134, 'a', 'y'], [.18, .5, 134, 78, 'a', 'e']], { size: .88, growl: 27, rattle: .75, breath: .8, drive: 2, jit: 80, vol: .42, send: .2 })
```


## 21. Enemy spells, helpers and relics

**`shroud`** · ensemble  
*Plays:* A Fighter with the shroud perk brushing past a Frighter.  
*Original sound:* 0.35 s, level ×2.4  
- at 0 s: band of air noise (around) 900 Hz sweeping down to 260, 0.35 s long, strong, swells in over 0.06 s
- at 0 s: pure tone 196 Hz sliding down to 116, 0.3 s long, soft, swells in over 0.04 s

```js
shroud: () => { noise(.35, { type: 'bandpass', f: 900, slide: 260, q: 1.6, vol: .4, attack: .06 }); tone(196, .3, { slide: -80, vol: .14, attack: .04 }); }
```

**`spirit`** · ensemble  
*Plays:* A relic calls a fighting spirit. Perk-like.  
*Original sound:* 0.42 s, level ×0.99  
- at 0 s: band of air noise (around) 500 Hz sweeping up to 2600, 0.3 s long, medium, swells in over 0.07 s
- at 0 s: pure tone 523 Hz sliding up to 784, 0.42 s long, soft, swells in over 0.06 s, wobbling 9 times a second, with echo
- at 0 s: pure tone 784 Hz sliding up to 1176, 0.42 s long, faint, swells in over 0.06 s, wobbling 9 times a second, with echo

```js
spirit: () => { noise(.3, { type: 'bandpass', f: 500, slide: 2600, q: 1.8, vol: .26, attack: .07 }); [523, 784].forEach((f, i) => tone(f, .42, { slide: f * .5, vib: 9, vol: .12 - i * .04, attack: .06, send: .4 })); }
```

**`spiritGuard`** · ensemble  
*Plays:* A spirit blocks a blow for you.  
*Original sound:* 0.8 s, level ×1.9  
- at 0 s: 4 pure tones together at 1175 Hz, 1760 Hz, 2637 Hz, 3520 Hz, longest 0.8 s, faint, with echo
- at 0 s: soft hollow tone 220 Hz sliding down to 160, 0.2 s long, strong
- at 0 s: thin hiss (above) 3000 Hz, 0.05 s long, strong

```js
spiritGuard: () => { ring([1175, 1760, 2637, 3520], .8, .07, { send: .35 }); tone(220, .2, { type: 'triangle', slide: -60, vol: .4 }); noise(.05, { type: 'highpass', f: 3000, vol: .4 }); }
```

**`soulcall`** · ensemble  
*Plays:* Death Touch; dolls' flying arms.  
*Original sound:* 0.76 s, level ×1.3  
- at 0 s: pure tone 523 Hz sliding up to 784, 0.7 s long, soft, swells in over 0.06 s, wobbling 7 times a second, with echo
- at 0 s: band of air noise (around) 700 Hz sweeping up to 4200, 0.55 s long, soft, swells in over 0.08 s
- at 0.03 s: pure tone 659 Hz sliding up to 988, 0.7 s long, faint, swells in over 0.06 s, wobbling 7 times a second, with echo
- at 0.06 s: pure tone 988 Hz sliding up to 1482, 0.7 s long, faint, swells in over 0.06 s, wobbling 7 times a second, with echo

```js
soulcall: () => { [523, 659, 988].forEach((f, i) => tone(f, .7, { t: at(i * .03), slide: f * .5, vib: 7, vol: .12 - i * .025, attack: .06, send: .45 })); noise(.55, { type: 'bandpass', f: 700, slide: 4200, q: 1.6, vol: .2, attack: .08 }); }
```

**`bellToll`** · ensemble · fixed pitch  
*Plays:* The Grave Bell perk tolls. Perk cue. Fixed pitch.  
*Original sound:* 3.4 s  
- at 0 s: 6 pure tones together at 147 Hz sliding down to 146, 294 Hz sliding down to 292, 354 Hz sliding down to 351, 441 Hz sliding down to 437, 617 Hz sliding down to 612, 794 Hz sliding down to 787, longest 3.4 s, medium, with echo
- at 0 s: band of air noise (around) 1900 Hz, 0.04 s long, medium

```js
bellToll: () => { [1, 2.0, 2.41, 3.0, 4.2, 5.4].forEach((m, i) => tone(147 * m, 3.4 - i * .45, { type: 'sine', vol: .30 / (1 + i * .5), slide: -1.2 * m, send: .7 })); noise(.04, { type: 'bandpass', f: 1900, q: .8, vol: .35 }); }
```

**`stoneHum`** · ensemble  
*Plays:* Turning to stone or a standing stone waking.  
*Original sound:* 1.1 s, level ×2.8  
- at 0 s: rough bright tone 110 Hz sliding up to 440, 0.85 s long, soft, swells in over 0.2 s, dulled above 1400 Hz
- at 0 s: band of air noise (around) 700 Hz sweeping up to 3600, 0.8 s long, soft, swells in over 0.4 s
- at 0.3 s: pure tone 1318 Hz, 0.8 s long, faint, with echo
- at 0.3 s: pure tone 1975 Hz, 0.7 s long, faint, with echo

```js
stoneHum: () => { tone(110, .85, { type: 'sawtooth', slide: 330, vol: .16, lp: 1400, attack: .2 }); ring([1318, 1975], .8, .04, { t: at(.3), send: .4 }); noise(.8, { type: 'bandpass', f: 700, slide: 3600, q: 2, vol: .16, attack: .4 }); }
```

**`stoneBurst`** · ensemble  
*Plays:* Stone shell bursting. Perk cue.  
*Original sound:* 1.2 s  
- at 0 s: thin hiss (above) 2400 Hz, 0.06 s long, strong
- at 0 s: 6 pure tones together at 1568 Hz, 2349 Hz, 3136 Hz, 4186 Hz, 5274 Hz, 74 Hz sliding down to 34, longest 1.2 s, strong, with echo
- at 0 s: muffled noise (below) 1600 Hz sweeping down to 200, 0.6 s long, strong
- at 0.08 s: thin hiss (above) 5200 Hz, 0.5 s long, soft, swells in over 0.03 s

```js
stoneBurst: () => { noise(.06, { type: 'highpass', f: 2400, vol: .7 }); ring([1568, 2349, 3136, 4186, 5274], 1.2, .07, { send: .5 }); tone(74, .8, { slide: -40, vol: .8 }); noise(.6, { type: 'lowpass', f: 1600, slide: 200, vol: .6 }); noise(.5, { t: at(.08), type: 'highpass', f: 5200, vol: .16, attack: .03 }); }
```


## 22. Game flow, menus, map and rewards

**`click`** · ensemble  
*Plays:* Any menu button that has no sound of its own.  
*Original sound:* 0.06 s, level ×1.6  
- at 0 s: soft hollow tone 620 Hz, 0.04 s long, soft, dulled above 1800 Hz
- at 0 s: pure tone 310 Hz, 0.06 s long, soft
- at 0 s: band of air noise (around) 2200 Hz, 0.01 s long, faint

```js
click: () => { tone(620, .045, { type: 'triangle', vol: .10, lp: 1800 }); tone(310, .06, { type: 'sine', vol: .10 }); noise(.012, { type: 'bandpass', f: 2200, vol: .04 }); }
```

**`pick`** · ensemble · fixed pitch  
*Plays:* Choosing a Fighter, reward, or map spot. Fixed pitch.  
*Original sound:* 0.23 s, level ×1.09  
- at 0 s: buzzy hollow tone 520 Hz, 0.1 s long, soft, dulled above 2500 Hz
- at 0.08 s: buzzy hollow tone 780 Hz, 0.15 s long, soft, dulled above 2500 Hz

```js
pick: () => { tone(520, .1, { type: 'square', vol: .12, lp: 2500 }); tone(780, .15, { t: at(.08), type: 'square', vol: .12, lp: 2500 }); }
```

**`reward`** · ensemble · fixed pitch  
*Plays:* The reward screen opens, code accepted, tutorial praise. Fixed pitch.  
*Original sound:* 0.62 s, level ×0.76  
- at 0 s: soft hollow tone 330 Hz, 0.35 s long, soft, with a little echo
- at 0.09 s: soft hollow tone 415 Hz, 0.35 s long, soft, with a little echo
- at 0.18 s: soft hollow tone 494 Hz, 0.35 s long, soft, with a little echo
- at 0.27 s: soft hollow tone 659 Hz, 0.35 s long, soft, with a little echo

```js
reward: () => [0, 4, 7, 12].forEach((s, i) => tone(mtof(64 + s), .35, { t: at(i * .09), type: 'triangle', vol: .2, send: .2 }))
```

**`ready`** · ensemble · fixed pitch  
*Plays:* The energy bar is full / a special thing is ready. Fixed pitch.  
*Original sound:* 0.3 s, level ×0.82  
- at 0 s: soft hollow tone 880 Hz, 0.12 s long, soft
- at 0.1 s: soft hollow tone 1320 Hz, 0.2 s long, soft

```js
ready: () => { tone(880, .12, { type: 'triangle', vol: .18 }); tone(1320, .2, { t: at(.1), type: 'triangle', vol: .18 }); }
```

**`pickup`** · ensemble · fixed pitch  
*Plays:* Ammo or energy picked up. Fixed pitch.  
*Original sound:* 0.2 s, level ×1.26  
- at 0 s: soft hollow tone 740 Hz, 0.08 s long, soft
- at 0.06 s: soft hollow tone 1110 Hz, 0.14 s long, soft

```js
pickup: () => { tone(740, .08, { type: 'triangle', vol: .16 }); tone(1110, .14, { t: at(.06), type: 'triangle', vol: .16 }); }
```

**`heal`** · ensemble · fixed pitch  
*Plays:* A heart is picked up or health restored. Fixed pitch. Perk cue.  
*Original sound:* 0.4 s, level ×1.07  
- at 0 s: pure tone 660 Hz, 0.2 s long, soft
- at 0.1 s: pure tone 990 Hz, 0.3 s long, soft

```js
heal: () => { tone(660, .2, { vol: .12 }); tone(990, .3, { t: at(.1), vol: .1 }); }
```

**`stage`** · ensemble · fixed pitch  
*Plays:* A stage begins (title card). Fixed pitch.  
*Original sound:* 2 s, level ×1.62  
- at 0 s: rough bright tone 55 Hz, 2 s long, medium, swells in over 0.5 s, dulled above 300 Hz, with echo
- at 0 s: rough bright tone 58 Hz, 2 s long, soft, swells in over 0.5 s, dulled above 300 Hz
- at 0 s: muffled noise (below) 300 Hz, 1.5 s long, soft, swells in over 0.6 s

```js
stage: () => { tone(55, 2, { type: 'sawtooth', vol: .25, lp: 300, attack: .5, send: .3 }); tone(58, 2, { type: 'sawtooth', vol: .2, lp: 300, attack: .5 }); noise(1.5, { f: 300, vol: .2, attack: .6 }); }
```

**`wave`** · ensemble · fixed pitch  
*Plays:* A new wave; a Versus round is announced. Fixed pitch.  
*Original sound:* 0.5 s, level ×3.21  
- at 0 s: rough bright tone 98 Hz sliding up to 128, 0.5 s long, medium, dulled above 500 Hz
- at 0 s: muffled noise (below) 400 Hz, 0.4 s long, soft

```js
wave: () => { tone(98, .5, { type: 'sawtooth', slide: 30, vol: .25, lp: 500 }); noise(.4, { f: 400, vol: .2 }); }
```

**`win`** · ensemble · fixed pitch  
*Plays:* Stage cleared, campaign won, Versus round won, unlock. Fixed pitch.  
*Original sound:* 1.22 s, level ×0.55  
- from 0 to 1.22 s: 7 quick bits of soft hollow tone, each about 0.5 s, between 262 and 1047 Hz, soft, with a little echo

```js
win: () => [0, 4, 7, 12, 16, 19, 24].forEach((s, i) => tone(mtof(60 + s), .5, { t: at(i * .12), type: 'triangle', vol: .2, send: .25 }))
```

**`over`** · ensemble · fixed pitch  
*Plays:* The Fighter dies / defeat. Fixed pitch (also played higher).  
*Original sound:* 1.95 s, level ×1.33  
- at 0 s: soft hollow tone 262 Hz, 0.9 s long, medium, with echo
- at 0.35 s: soft hollow tone 220 Hz, 0.9 s long, medium, with echo
- at 0.7 s: soft hollow tone 175 Hz, 0.9 s long, medium, with echo
- at 1.05 s: soft hollow tone 131 Hz, 0.9 s long, medium, with echo

```js
over: () => [0, -3, -7, -12].forEach((s, i) => tone(mtof(60 + s), .9, { t: at(i * .35), type: 'triangle', vol: .22, send: .3 }))
```

**`gong`** · ensemble · fixed pitch  
*Plays:* Versus "Fight!" and time up. Fixed pitch.  
*Original sound:* 2.2 s, level ×1.7  
- at 0 s: 6 pure tones together at 196 Hz sliding down to 194, 396 Hz sliding down to 393, 537 Hz sliding down to 533, 737 Hz sliding down to 731, 1000 Hz sliding down to 992, 92 Hz sliding down to 62, longest 2.2 s, medium, with echo
- at 0 s: band of air noise (around) 2300 Hz, 0.05 s long, medium

```js
gong: () => { [1, 2.02, 2.74, 3.76, 5.1].forEach((m, i) => tone(196 * m, 2.2 - i * .34, { type: 'sine', vol: .26 / (1 + i * .55), slide: -1.5 * m, send: .5 })); noise(.05, { type: 'bandpass', f: 2300, q: .8, vol: .3 }); tone(92, .3, { slide: -30, vol: .3 }); }
```

**`tick`** · ensemble  
*Plays:* Versus clock's last seconds; a Tesla device charging.  
*Original sound:* 0.04 s, level ×7  
- at 0 s: buzzy hollow tone 1180 Hz, 0.04 s long, soft, dulled above 3000 Hz
- at 0 s: band of air noise (around) 3400 Hz, 0.02 s long, soft

```js
tick: () => { tone(1180, .045, { type: 'square', vol: .1, lp: 3000 }); noise(.02, { type: 'bandpass', f: 3400, q: 2, vol: .2 }); }
```

**`ko`** · ensemble  
*Plays:* Versus knock-out.  
*Original sound:* 1.45 s, level ×1.25  
- at 0 s: deep brown rumble 190 Hz, 1.1 s long, strong
- at 0 s: rough bright tone 120 Hz sliding down to 42, 0.8 s long, medium, dulled above 700 Hz
- at 0 s: band of air noise (around) 900 Hz sweeping down to -600, 0.28 s long, strong
- at 0.05 s: pure tone 98 Hz sliding down to 92, 1.4 s long, soft, with echo
- at 0.05 s: pure tone 147 Hz sliding down to 141, 1.4 s long, soft, with echo

```js
ko: () => { rumble(1.1, .7, 190, { attack: .004 }); tone(120, .8, { type: 'sawtooth', slide: -78, vol: .3, lp: 700 }); noise(.28, { type: 'bandpass', f: 900, slide: -600, q: .7, vol: .4 }); [98, 147].forEach(f => tone(f, 1.4, { t: at(.05), type: 'sine', vol: .16, slide: -6, send: .7 })); }
```


---
Checked by script against the game: 327 sound effects, each listed once.
