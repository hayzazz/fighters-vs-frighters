# Sounds and music for the Sinister Sector (instructions for Codex)

**Your job:** use your Sound module to record **31 new sound effects** and **2 pieces of music** for the newest stage of *Fighters vs Frighters*, and put them into the game. This document says exactly what each one must sound like. Everything else in the game already has its sound: **leave all of it as it is.**

The owner is not a programmer. Talk to them in short, plain sentences about what they will hear. Make one group at a time (see "Order of work"), let them listen, and wait for their answer before you go on.

## The place and the mood

*Fighters vs Frighters* is a horror side-scrolling beat 'em up drawn in cartoon pixel art. Style of all sound: **spooky, playful, punchy. A Halloween cartoon with real weight behind the blows.** Not realistic gore, not 8-bit chiptune.

**Sinister Sector:** a dirt road at night along the fence of a secret military airfield. Barbed wire, warning signs, a control tower, a turning radar dish. Far away lies an enormous crashed alien spaceship, smoking. Stars, and now and then a small flying saucer passes. Nobody is on guard any more. What came out of the ship is on the road.

Three families of sound keep the stage together:

| Family | Who | Made of |
| --- | --- | --- |
| **Dry and bony** | Grey Alien | breath, thin throat, long fingernails |
| **Wet and alive** | Crawler, Infested Soldier, Alien Worm, the Commander's tendrils | chitin clicks, stretched rubber, wet leather, soil |
| **Violet energy** | the Commander's rifle, teleport, EMP Cube | glassy hum, electric buzz, a low thud of pressure. All purple light in this stage shares this one voice |

## Rules that apply to every sound

- **Everything must be original** and allowed in a game that is sold on Steam. No samples, melodies or sound-alikes of any film, game, series or song. In particular no imitation of famous film aliens, laser swords, ray guns or flying-saucer themes, and no voice that imitates a real person.
- **No real words in any language.** Voices are growls, clicks and made-up syllables.
- **No music and no background noise inside an effect.** No room hiss, no wind bed. Short reverb tails only where this document asks for them.
- **One sound, one event.** The game itself layers several sounds: the swing, the blow, and a soft sound for what is hit. So do not add a human grunt, a victim's cry or footsteps.
- **The sound starts at once.** The first audible sample comes within 5 ms of the start of the file. Cut any silence in front. This also goes for sounds that swell: they start quietly, but they start immediately.
- **Takes.** Make **3 takes** of the sounds marked "3 takes" and **2 takes** of all others. Takes are siblings: the same sound with small differences, never identical.
- **Pitch.** The game plays files a little faster or slower (about 0.9 to 1.1 times, some down to 0.7 or up to 1.3). Check that each file still works then. "Fixed pitch" means that the game never varies it.
- **Level.** RMS over the whole clip between -25 and -12 dBFS, peaks below 0 dBFS (aim for -3). "Loud" below means near -14, "medium" near -18, "soft" near -22.
- **Heard often.** Nothing may be tiring after two hundred times: no piercing highs, no long ringing.

---

## Group 1: Grey Alien

The common Frighter minion of this stage. Tall, lanky, naked grey skin, a big oval head, black eyes, a tiny mouth full of sharp teeth. Walks up to you without hurry and strikes with his long arms.

### `greyCall` (0.5 to 0.7 s, medium, 2 takes)
*Plays:* when he attacks or dies, not every time.
*Sounds like:* a thin, dry, throaty creak that turns into a breathy whine. Begin with a short rising "ih" like a door hinge in a throat, then a longer falling "eee-uuh" with a fast flutter in it, as if two vocal cords were not in time. Mostly breath and rattle, pitch somewhere between 250 and 600 Hz. Under it a very faint, wobbling, glassy tone that falls. Small reverb tail. Curious and wrong, not a scream.

### `greyClaw` (0.15 to 0.2 s, medium, 2 takes)
*Plays:* the moment his arm swings.
*Sounds like:* a thin, fast whoosh of a long, bony arm, rising in pitch, with a dry scrape of fingernails at its fastest point (about 0.08 s in). Light, no thud: the hit has its own sound.

---

## Group 2: Crawler

Green-black, half insect and half lizard, as big as a dog. Comes in groups of three. Climbs up the edge of the screen and along the top, drops on the player, then runs after him on the ground. Each one is small and weak, and several are heard together: **keep all Crawler sounds short, light and high enough not to cover the others.**

### `crawlClimb` (0.12 to 0.15 s, soft, 3 takes)
*Plays:* about five times a second while a Crawler climbs on the wall or ceiling.
*Sounds like:* four or five quick, dry ticks of hard claw tips on concrete, uneven like many small feet. Hollow and close. No tail, no low end. It repeats all the time, so it must be modest and never form a clear beat.

### `crawlCall` (0.3 to 0.4 s, medium, 2 takes)
*Plays:* as a warning when a Crawler hangs above the player and is about to let go; also sometimes when one attacks or dies.
*Sounds like:* a falling insect hiss with a fast chatter of mandibles in it, 7 or 8 clicks in a quarter of a second, and a little reptile throat underneath. It must be easy to recognise: this is the player's signal to step aside.

### `crawlDrop` (0.3 to 0.4 s, medium, 2 takes)
*Plays:* when it lets go and falls.
*Sounds like:* a short screech that rises from a croak to a shrill "eeh", with air rushing past. No landing at the end.

### `crawlLand` (0.12 to 0.15 s, medium, 2 takes)
*Plays:* when it lands on the dirt road.
*Sounds like:* a small, dull thump of a light body on packed earth, then three quick claw clicks as it finds its feet.

### `crawlBite` (0.1 to 0.12 s, medium, 3 takes)
*Plays:* when it bites.
*Sounds like:* a quick double snap of hard jaws, "k-tck", the second click lower than the first, like garden shears made of shell. Slightly wet. No growl.

---

## Group 3: Infested Soldier

A soldier in torn olive uniform and helmet. Something black has grown through him: spikes on his head, a tendril at his shoulder, glowing green eyes. He stays at a distance. His hand turns into a thick black limb that shoots out across the street.

### `soldierCall` (0.7 to 0.9 s, medium, 2 takes)
*Plays:* when he attacks or dies, not every time.
*Sounds like:* a hollow human moan, low (60 to 100 Hz), that is taken over halfway by something else: the voice breaks into a wet gurgle with a second, rattling voice behind it. Like a man trying to speak under water. No words.

### `limbWind` (0.5 to 0.6 s, medium, 2 takes)
*Plays:* as a warning while his arm swells up, 0.8 s before it shoots out.
*Sounds like:* wet rubber and leather twisted tight, rising slowly in pitch and pressure, with two or three small squelchy pops as the arm grows. It ends in tension, without release.

### `limbStretch` (0.4 to 0.6 s, loud, 2 takes)
*Plays:* when the limb shoots out; it slides back in the second half of the sound.
*Sounds like:* a fast, heavy, elastic whoosh that rises, a whip-like wet crack at full length (about 0.15 s in), then a shorter, quieter slurp as it is pulled back. Thick as a fire hose, not thin like a whip.

### `limbHit` (0.15 to 0.2 s, loud, 2 takes)
*Plays:* when the limb hits a Fighter.
*Sounds like:* a heavy, wet slap with a deep thud beneath it, like a soaked rope as thick as an arm. Short. No voice.

---

## Group 4: Alien Worm

Rare and strong. As thick as a barrel, green-brown, with a large round mouth full of teeth. It digs towards the player, and only cracks and heaps of earth show where it is. Then it bursts out of the ground and bites. **Everything about it is big and low.**

### `wormDig` (0.4 to 0.5 s, soft, 3 takes)
*Plays:* about three times a second while it digs, one after the other.
*Sounds like:* earth and small stones pushed aside by something heavy just below the surface: a dull, low rumble with gravel crumbling on top. Soft beginning and soft end, so that the repeats flow into each other.

### `wormRumble` (0.7 to 0.8 s, medium, 2 takes)
*Plays:* when the cracks stop moving, 0.6 s before it bursts out. This is the player's warning.
*Sounds like:* the digging stops, and the ground trembles: a deep rumble (45 to 70 Hz with enough overtones for small speakers) that swells from quiet to strong, with pebbles starting to dance. Ends at its strongest.

### `wormRise` (0.6 to 0.8 s, loud, 2 takes)
*Plays:* when it breaks through the road.
*Sounds like:* an explosion of earth. A hard, dull burst at the very start, clods and stones raining down, and under it a huge throat opening with a hollow, wet "hoooh" that rises.

### `wormCall` (0.5 to 0.7 s, medium, 2 takes)
*Plays:* as it draws back to bite, 0.5 s before the bite; also when it dies.
*Sounds like:* a giant, hollow gullet breathing in and growling: it rises first and then falls, with a slow rattle as if the voice had to pass rows of teeth. Like a monstrous bullfrog in a drainpipe.

### `wormBite` (0.3 to 0.4 s, loud, 2 takes)
*Plays:* when its mouth comes down.
*Sounds like:* a short rush of air, then at about 0.08 s a massive, wet clamp: many teeth closing at once, with a deep body blow, and a little earth crumbling after it.

### `wormSink` (0.6 to 0.7 s, medium, 2 takes)
*Plays:* when it goes back into the ground.
*Sounds like:* a large, wet body sliding down a tight tunnel, falling in pitch, and loose earth closing over it. Ends muffled.

---

## Group 5: The Cosmic Commander, first half of the fight

The boss. Two and a half metres tall, grey skin under black-and-purple armour, a helmet with a dark visor, a mouth full of fangs, a purple cube in the middle of his chest. Cold and disciplined: in this half his sounds are **precise and mechanical**.

### `teleport` (2.5 s, medium, 2 takes, fixed pitch)
*Plays:* at his entrance. A column of purple light comes down and he is put together inside it.
*Sounds like:* a low, glassy hum that fades in and climbs steadily for two and a half seconds. Around it a shimmer that becomes denser and denser: many small crystal blips, scattered like sparks that find their place. Majestic and a little frightening. It builds up and **does not resolve**: the next sound, `teleportIn`, starts exactly 2.5 s after this one and finishes it. So be at full strength at 2.5 s and stop shortly after (no more than 0.15 s of fade).

### `teleportIn` (0.7 to 1 s, loud, 2 takes, fixed pitch)
*Plays:* when he stands there and the light breaks off.
*Sounds like:* a sharp downward zap that ends in a deep, soft thud of pressure, as if the air had been pushed aside, then a short, cold, metallic ring that fades.

### `sayCommander` (3 to 3.4 s, medium, 2 takes, fixed pitch)
*Plays:* his speech before the fight. A purple speech bubble fills with letters of an unknown alphabet.
*Sounds like:* an alien officer giving an order. A **deep, clipped, commanding voice** in a language that does not exist: 11 to 13 short, hard syllables in three groups ("three short sentences") with clear pauses, falling firmly at the end of each group. Between some syllables a dry click of the tongue or jaw. A second voice doubles the first a fifth higher, thinner and slightly late, as if a translator in his helmet spoke along. A little metallic helmet echo. No hiss, no whisper.
*Must differ from* `sayDreamer`, the other boss with an unknown language: that one is slow, wet and under water, many mouths at once. The Commander is **dry, exact, military**.

### `commanderCall` (0.7 to 0.9 s, loud, 2 takes)
*Plays:* when he attacks or dies, not every time, and once when his armour breaks.
*Sounds like:* a short bark and then a long, falling, grating roar with the same doubled voice as in `sayCommander` and a touch of electric distortion.

### `rifleCharge` (0.6 to 0.7 s, medium, 2 takes)
*Plays:* as a warning while he aims, 0.8 s before the first shot; also at the end of his speech.
*Sounds like:* a mechanical click, then a violet energy whine that rises smoothly and gets brighter, with a light flutter. Clean and threatening. Stops at the top, no shot.

### `rifleShot` (0.2 to 0.3 s, loud, 3 takes)
*Plays:* each laser shot. Three in a row, 0.17 s apart.
*Sounds like:* a hard energy bolt leaving a heavy weapon: a dense, buzzing "zhum" that drops fast in pitch, with a punch in the chest at the start and a tiny hiss of hot air after it. Heavier and darker than a toy ray gun, **no "pew"**. Short enough that three shots stay separate.

### `rifleButt` (0.2 s, medium, 2 takes)
*Plays:* when he strikes with the rifle because somebody is too close.
*Sounds like:* a short, heavy swing of a solid object, and a dull metallic clack of the weapon's parts at about 0.07 s. The hit itself has its own sound.

---

## Group 6: The Cosmic Commander, second half of the fight

At half health he drops the rifle. Black tendrils burst from his back, the visor breaks and shows small black eyes, his claws grow, and the cube tears loose from his chest and floats above his head. From now on he is **fast, wet and animal**, and the cube is the only machine left.

### `commanderBreak` (1.6 to 2 s, loud, 2 takes)
*Plays:* once, over the whole change. The moments must match the picture:
- **0 s:** a heavy crack through thick armour.
- **about 0.35 s:** the rifle falls on the road: a dull metal clatter.
- **0.5 to 1.5 s:** something swells under the armour: creaking, stretching, rising in pitch.
- **about 0.7 to 1.1 s:** four wet, tearing bursts close together, as the tendrils come out.

Do not add a roar or breaking glass: the game plays `commanderCall` and a shattering sound with it.

### `commanderClaw` (0.15 to 0.2 s, medium, 3 takes)
*Plays:* each blow with his claws, two in quick succession.
*Sounds like:* a fast, broad slash of long, hard claws: three or four blades a hair apart, rising, with a short animal snarl of air in it. Bigger and more aggressive than `greyClaw`.

### `tendrilWind` (0.9 to 1 s, medium, 2 takes)
*Plays:* as a warning before his tendrils strike. The long attack follows 1.05 s after this starts.
*Sounds like:* six thick tendrils coiling and tightening behind him: wet rubber creaking, small sticky pops that come faster and faster, a low groan beneath that climbs. Related to `limbWind`, but larger and with more strands.

### `tendrilLash` (0.25 to 0.3 s, loud, 2 takes)
*Plays:* when the tendrils whip at somebody close.
*Sounds like:* three heavy, wet whips almost at the same time (0, 0.05 and 0.1 s), and one fat crack at the end.

### `tendrilStretch` (0.7 to 0.9 s, very loud, 2 takes)
*Plays:* his biggest attack. All tendrils shoot along the street, nearly as wide as the screen, and slide back.
*Sounds like:* the large version of `limbStretch`. A deep, roaring, elastic rush that fills the picture within 0.2 s, a thick crack at full length, the ground shaking under it, then from about 0.42 s a long wet slither as they are pulled back.

### `cubeCharge` (exactly 1 s, medium, 2 takes, fixed pitch)
*Plays:* every 5 seconds: the cube over his head glows for one second, then it goes off. The player must dash **at the end of this sound**, so it works like a countdown.
*Sounds like:* a violet electric hum that rises steadily by about two octaves over one second. Over it, clear electronic ticks that come faster and faster, at 0, 0.25, 0.45, 0.6, 0.72, 0.81, 0.88 and 0.94 s. No release at the end: cut off cleanly at 1 s. Must be audible in the middle of a fight, but not shrill.

### `cubePulse` (0.5 to 0.7 s, loud, 2 takes, fixed pitch)
*Plays:* right after `cubeCharge`, when the electromagnetic pulse goes off.
*Sounds like:* a deep, round "whoomp" of pressure at the very start. All the electricity falls down in pitch at once as if the power in a whole building had failed, with fine crackling dying away. Short, dark tail.

---

## Music: `sector` and `sector-boss`

Two pieces with **the same theme**: one for the three waves, one for the boss. Instrumental, no singing with words.

**Technical**
- Stereo, 48 kHz, MP3 at 192 kbit/s.
- The loop is **60 to 120 s** long, a whole number of bars, and repeats with **no audible seam**: reverb and ringing notes from the end must already sound at its beginning. No intro that is heard only once, no fade-out.
- In front of the loop, place half a second that is identical to the last half second of the loop. `start` is then 0.5 and `duration` is the exact length of the loop in seconds. Leave a little music after the loop end too.
- Level in the loop: RMS between -25 and -21 dBFS per channel, peaks below -3 dBFS. Left and right clearly different, but not separate worlds.
- Leave room for the effects: not much between 2 and 5 kHz, and no constant loud noise.

### `sector`: the waves
- **Picture:** walking alone at night along a fence you should not be at, while something answers the radar.
- **Tempo and key:** about 88 beats per minute, 4/4, C-sharp minor, with an uneasy lowered second (D natural) and lowered fifth (G natural) here and there.
- **The theme:** four notes, like a signal from far away that nobody answers: a long note, a step up, a wide fall, and a note that hangs in the air unresolved. Write it yourself. It returns every 8 bars, each time in another colour: glassy bells, a lonely electric guitar with tremolo, a trembling old electronic instrument. Do not write anything that resembles a known film or television theme for aliens, and avoid the famous five-note greeting.
- **Underneath:** a soft, round radar "ping" on the first beat of every second bar, with a long echo. A low, pulsing synthesizer bass in eighth notes, like a generator behind a wall. A dry, muted military snare, very quiet, that plays only parts of a march, as if the soldiers were missing.
- **Shape (example for 32 bars, about 87 s):** 8 bars of pulse, ping and the first call; 8 bars with the snare and the guitar; 8 bars that are thinner and stranger, with slow, sliding strings; 8 bars with everything, which lead back to the beginning.
- **Mood:** tense, mysterious, slightly ironic, like an old science-fiction comic. Never so busy that it gets on the nerves while fighting.

### `sector-boss`: the Cosmic Commander
- **The same four notes**, the same key, the same radar ping, clearly recognisable. About **132 beats per minute**.
- The march has found its soldiers: full, hard drums, a driving, distorted synth bass in sixteenths, short low brass or brass-like synthesizer hits. The theme is now played loud and low, like an order, and answered by a high, cold, glassy line in violet colour.
- Every 8 bars a break of one bar: the power seems to fail, only a falling electric hum is left, then everything comes back in. (It mirrors his cube. It need not match its timing.)
- **Mood:** strict, powerful, dangerous, and still fun. Loop 60 to 90 s.

---

## How to put them into the game

The game already knows all 31 names and both pieces of music. Until your files are there, it plays simple generated stand-ins (the recipes with the same names in the list `SFX` in `js/audio.js`, and the sector's entry in `THEMES`). You may listen to them for **timing and length**. They are not the goal: **this document is.**

**Effects**
1. Every take is a **mono, 24 kHz, 16-bit PCM WAV**, base64 encoded.
2. Add your entries to `sounds/ensemble.js`. That file is one line: `document.currentScript.bank={"name":["<base64 WAV>","<base64 WAV>"], ...};` Load it with a script, add the 31 names, write it back. **All other entries must stay exactly as they are**; compare them before and after.

**Music**
1. Write two new files, `sounds/sector.js` and `sounds/sector-boss.js`, each one line: `document.currentScript.bank={"audio": "<base64 MP3>", "start": 0.5, "duration": <seconds>};`

**Limits**
- All files in `sounds/` together must stay under 115 MB. They have about 99 MB now, so the new ones may take up to 14 MB.
- Keep your full-quality originals outside the project folder.
- Do **not** change `js/game.js` (except for the version number) or `js/audio.js`.
- Do **not** run `extras/tools/sound_effects.py`, `review_audio.py`, `grave_audio.py` or `stage_music.py`: they rebuild old sounds and would overwrite the current ones.
- Never write keys, passwords or tokens into a file.

**Checks**
- `python3 extras/tests/audio_levels.py` (needs Python with NumPy and bpy) tests levels, starts, number of takes and the loop joins.
- `python3 extras/tests/build.py` builds the release and starts it.
- Listen to everything in `extras/Sound-Preview.html` (double-click) and in the game: main menu, Practice mode, stage Sinister Sector, then each Frighter and the boss. Play `teleport` followed by `teleportIn`, and `cubeCharge` followed by `cubePulse`, to hear whether the pairs fit.

**Finish**
- Raise the last number of `GAME_VERSION` in `js/game.js` by one, write what changed at the top of `extras/CHANGELOG.md`, add the tools, sources and licences you used to `extras/AUDIO_CREDITS.md`, and commit with one plain sentence. **Do not push:** the owner does that.

## Order of work

Stop after each step and let the owner listen.

1. Three samples to agree on the direction: `greyCall`, `rifleShot` and `tendrilStretch`.
2. Groups 1 and 2: Grey Alien and Crawler.
3. Groups 3 and 4: Infested Soldier and Alien Worm.
4. Groups 5 and 6: The Cosmic Commander.
5. Music: first 30 seconds of `sector`, then, once the owner likes it, both pieces.

## Checklist

`greyCall` `greyClaw` · `crawlClimb` `crawlCall` `crawlDrop` `crawlLand` `crawlBite` · `soldierCall` `limbWind` `limbStretch` `limbHit` · `wormDig` `wormRumble` `wormRise` `wormCall` `wormBite` `wormSink` · `teleport` `teleportIn` `sayCommander` `commanderCall` `rifleCharge` `rifleShot` `rifleButt` · `commanderBreak` `commanderClaw` `tendrilWind` `tendrilLash` `tendrilStretch` `cubeCharge` `cubePulse` · music `sector` `sector-boss`
