# Fighters vs Frighters audio

## Sinister Sector and Werewolf howls (0.1.138)

OpenAI Sound supplied original creature, movement, weapon and energy recordings, a wolf call and two instrumental beds. The new effects use edited variations, original synthesis and timed layers. The Commander’s orders use nonverbal pulses shaped from his roar. The four howl cues mix the game’s existing Sound howl with the new call. The Worm’s emergence and the Commander’s armour break retain the game's live synthesis.

The original C-sharp minor signal (G-sharp, A, C-sharp, F-sharp), radar ping, bass, percussion, brass and power cuts were sequenced and mixed with Python and NumPy. FFmpeg encoded the stereo music using libmp3lame at 192 kb/s. The effects use 24 kHz mono PCM. Sound output is used under the account’s applicable OpenAI terms. No third-party recordings were added. Python (PSF), NumPy (BSD-3-Clause), FFmpeg (LGPL/GPL depending on build) and LAME (LGPL) were production tools only.

## Stereo stage remasters

All 15 stage and tutorial tracks and 14 boss tracks use the original score generators at 48 kHz. The new mix adds stereo room reflections, gentle tonal balancing and peak control. The game streams one 192 kb/s stereo MP3 pack at a time and blends both channels at the loop point. The live menu, map and fallback themes are unchanged.

Run extras/tools/remaster.py with NumPy and bpy in an empty output directory to create WAV masters and game packs. Existing music packs in the output directory are skipped. Copy only the finished music packs to sounds before rebuilding the release.

## Melee swings

Jaggy and Jracula each use one isolated Sound arm swing with two speed variations. The edits reduce microphone rumble and fade the edges.

## Character audio update

Sound supplied a single adult wolf howl shared by Jaggy and the Alpha and a new Swamp Witch performance including the closing cackle. Both are mono 24 kHz PCM WAVs with trimmed edges and adjusted gain.

## Version 0.1.128

Sound provided new dialogue, animal calls, laughs, attacks and character performances. Some takes are pitch, timing and mix variations of a shared performance. The boss pitch changes use the previous performances. Shinigami’s Japanese shout continues the previous recording. The lever and bolt impacts use the existing sword and shuriken sounds.

The solo howl edits isolate one call in the U.S. Fish and Wildlife Service recording credited below. The Baron uses only the approved second performance. The Witch’s existing line stays in place.

Open the local audio masters copy of Review-128.html to audition the 77 revised PCM WAVs and export feedback.

## Version 0.1.127

Jaggy and the Alpha Wolf use four excerpts of [Wolf howls](https://commons.wikimedia.org/wiki/File:Wolf_howls.ogg) by the U.S. Fish and Wildlife Service, public domain. The public copy is Ogg Vorbis. Excerpts were filtered, slowed, trimmed and faded, then stored as uncompressed 24 kHz PCM WAVs.

## Version 0.1.126

Sound supplied the recorded performances used for the Ultimate cries and new boss voices. The Shinigami speaks Japanese. The Swamp Witch keeps her existing spoken line and has a new cackle. The howls layer the original game howl with a growl. The live menu and map score uses the original notes and timing with new music-box tones, bowed strings, bells and stereo room reflections.

Open Voice-Review.html to hear the two uncompressed game takes for each changed cue and the first 32 bars of the shared theme. The GIFs show example triggers. Playback in combat can vary with pitch, volume and other effects. Use Export feedback to save decisions outside the browser.

## Version 0.1.125

The main menu and campaign map use the original live music-box score from the game. Stage and boss tracks are unchanged.

Chromium rendered the original Web Audio effects at 48 kHz using the game’s own pitch curves, levels, noise and echo. The remaster blends in quieter textures from the existing Sound recordings, shaped to the original envelopes. Voice processing uses broad spectral bands to bring out breath and resonance while retaining the original pitches. The mixes have short fades and controlled peaks. The game loads 664 uncompressed 24 kHz mono PCM WAV takes across 327 cues. Local 48 kHz masters are under extras/audio/masters/remastered.

## Previous versions

Version 0.1.124 uses Sound for the new combat effects, wordless vocal performances and original instrumental menu and map themes. The two new scores loop after 64 and 80 seconds respectively. Their stereo masters live in the local audio archive. The game uses uncompressed mono 24 kHz PCM WAV playback for both tracks and all effects. Stage and boss music is unchanged.

The two effects packs contain uncompressed mono 24 kHz PCM WAV files, 16 bits per sample. Version 0.1.123 uses new Sound recordings for John, weapon impacts and material layers. The game’s original synthesis recipes guided the timing, pitch and layering. The 63 cues have 130 variations made by editing and combining recordings, including a wordless human battle cry for John’s Ultimate. The other Fighters keep their previous Sound battle cries. The three existing wolf howl cues were retained and decoded to PCM. The game varies timing, pitch and layers across related actions. Music and the live synthesis fallback are separate from these recordings.

The shipped packs are the current effects masters for distribution. The historical synthesis tools below produce the previous effects and should only be used in a scratch copy. The full-resolution Sound sources are archived separately from the game.

## Historical production notes

All shipped music and effects were made offline for this game. They use original note sequences, instrument models, generated room responses, seeded noise and wordless vocal synthesis. The existing project supplies effect timing, vowel gestures and fallback synthesis. No imported samples, performances, third-party compositions or Sound trial clips are in these packs.

The offline tools were Python 3.13 (PSF licence), NumPy 2.5 (BSD-3-Clause), Node.js 26 (MIT) and Blender 5.3's Python module (GPL-3.0-or-later) with Audaspace (Apache-2.0) for encoding and readback. No production tool binaries ship with the game. Playback uses Web Audio.

## Rebuilding the previous edition

Use Python with NumPy and bpy installed and Node.js on the path. Run in this order.

1. `python tools/grave_audio.py` renders the approved Gloomy Grave arrangements and first 49 effects.
2. `python tools/stage_music.py` renders the other stages, tutorial, menu and boss arrangements. Pass stage keys such as `menu carnival` for a partial render. The menu and carnival have new melodies. The original tunes are available through the fallback and the Old buttons.
3. `python tools/sound_effects.py` calls `tools/sound_cues.cjs` to collect timing and variation data, then renders all effects outside the first bank. It models resonances, transients, moving formants and breath.
4. `python tools/review_audio.py` replaces selected takes and adds separate cues for actions that previously shared one sound. Run this last after any effects rebuild.
5. `python tests/audio_levels.py` independently decodes the shipped audio, checks measurements and simulates 20 simultaneous effects.
6. `python tools/release.py`, then `node desktop/copygame.js` and `node tests/audio.cjs` check distribution and simulated playback. The last check uses mock Web Audio nodes. Also test in real browsers and the desktop client.

## Previous delivery and measurements

The packs use mono 24 kHz audio. Base effects use 16-bit FLAC or 64 kb/s MP3. The revised effects use 96 kb/s MP3. Music uses 48 kb/s MP3 for Gloomy Grave and 40 kb/s elsewhere. Uncompressed renders stay out of the release. Only the current music pack is requested. Effects are decoded in advance and each name has two or three takes.

The score wraps note tails and room responses across the boundary. Half a second of repeated material at each end keeps codec padding outside playback. The game blends the final 40 ms with the matching prefix before the join. The check compares the sample difference across the join against ordinary differences inside the decoded loop.

Reported levels are sample peaks and whole-clip RMS in dBFS. Onset is time to the first sample at or above −60 dBFS. RMS is a proxy for loudness. The overload simulation bypasses the compressor and voice caps and uses the final output curve at full volume. Timing, perceived balance, fatigue and audible seams still need listening checks.

Double-click `Sound-Preview.html` to compare versions. It is excluded from the release.
