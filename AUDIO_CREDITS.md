# Fighters vs Frighters audio

## Sources and tools

All shipped music and effects were made offline for this game. They use original note sequences, instrument models, generated room responses, seeded noise and wordless vocal synthesis. The existing project supplies effect timing, vowel gestures and fallback synthesis. No imported samples, performances, third-party compositions or Sound trial clips are in these packs.

The offline tools were Python 3.13 (PSF licence), NumPy 2.5 (BSD-3-Clause), Node.js 26 (MIT) and FFmpeg with LAME (from the imageio-ffmpeg package) for encoding and readback. No production tool binaries ship with the game. Playback uses Web Audio.

## Rebuilding from the project root

Use Python with NumPy and imageio-ffmpeg installed and Node.js on the path. `python tools/sounds.py` does steps 1 to 4 at once, in about seven minutes. Single steps, in this order:

1. `python tools/grave_audio.py` renders the approved Gloomy Grave arrangements and first 49 effects.
2. `python tools/stage_music.py` renders the other stages, tutorial, menu and boss arrangements. Pass stage keys such as `menu carnival` for a partial render. The menu and carnival have new melodies. The original tunes are available through the fallback and the Old buttons.
3. `python tools/sound_effects.py` calls `tools/sound_cues.cjs` to collect timing and variation data, then renders all effects outside the first bank. It models resonances, transients, moving formants and breath.
4. `python tools/review_audio.py` replaces selected takes and adds separate cues for actions that previously shared one sound. Run this last after any effects rebuild.
5. `python tests/audio_levels.py` independently decodes the shipped audio, checks measurements and simulates 20 simultaneous effects.
6. `python tools/release.py`, then `node desktop/copygame.js` and `node tests/audio.cjs` check distribution and simulated playback. The last check uses mock Web Audio nodes. Also test in real browsers and the desktop client.

## Delivery and measurements

The packs use 48 kHz MP3 with a variable bit rate: effects in mono at about 130 kb/s, music in stereo at about 150 kb/s. Uncompressed renders stay out of the release. Only the current music pack is requested. Effects are decoded in advance and each name has two or three takes.

The score wraps note tails and room responses across the boundary. Half a second of repeated material at each end keeps codec padding outside playback. The game blends the final 40 ms with the matching prefix before the join. The check compares the sample difference across the join against ordinary differences inside the decoded loop.

Reported levels are sample peaks and whole-clip RMS in dBFS. Onset is time to the first sample at or above −60 dBFS. RMS is a proxy for loudness. The overload simulation bypasses the compressor and voice caps and uses the final output curve at full volume. Timing, perceived balance, fatigue and audible seams still need listening checks.

Double-click `Sound-Preview.html` to compare versions. It is excluded from the release.
