/* FIGHTERS VS FRIGHTERS - packed audio with live synthesis as fallback.
   window.NBAudio.sfx(name, pitch, volume) | .music(stageIndex, boss) | .stopMusic() | .toggleMute() | .resume() */
(function () {
  let seed = Date.now() >>> 0;
  const MR = () => ((seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296);      // the sounds draw their own lots: in an online match the game's have to come out the same on both computers
  let ac = null, master, sfxG, musG, noiseBuf, crackBuf, rumbleBuf, bus, sfxEcho, PF = 1, VF = 1, sfxOn = true, musicOn = true, vS = .7, vM = .7, theme = null, step = 0, nextT = 0, timer = null, boss = false, stageI = 0;
  const mtof = m => 440 * Math.pow(2, (m - 69) / 12);
  const rnd = (a, b) => a + MR() * (b - a), pick = a => a[Math.floor(MR() * a.length)];

  // 70% is the loudness the sounds were mixed at; 100% is half as loud again
  const curve = v => v <= 0 ? 0 : Math.pow(v / .7, 1.25);
  function setGains() { if (!ac) return; sfxG.gain.value = sfxOn ? .55 * curve(vS) : 0; musG.gain.value = musicOn ? .55 * curve(vM) : 0; }
  const echo = out => { const d = ac.createDelay(1), fb = ac.createGain(), wet = ac.createGain(); d.delayTime.value = .38; fb.gain.value = .38; wet.gain.value = .2; d.connect(fb); fb.connect(d); d.connect(wet); wet.connect(out); return d; };
  function init() {
    if (ac) return true;
    const A = window.AudioContext || window.webkitAudioContext; if (!A) return false;
    ac = new A(); master = ac.createGain(); master.gain.value = 0.8; const lim = ac.createDynamicsCompressor(); lim.threshold.value = -4; lim.knee.value = 3; lim.ratio.value = 14; lim.attack.value = .003; lim.release.value = .12; master.connect(lim); const ceiling = ac.createWaveShaper();
    ceiling.curve = Float32Array.from({length: 2049}, (_, i) => {
      const x = i / 1024 - 1;
      return Math.abs(x) < .75 ? x : Math.sign(x) * (.75 + .19 * Math.tanh((Math.abs(x) - .75) / .19));
    });
    lim.connect(ceiling); ceiling.connect(ac.destination);      // a limiter, so loud settings never crackle
    sfxG = ac.createGain(); sfxG.connect(master);
    musG = ac.createGain(); musG.connect(master); setGains(); bus = sfxG;
    sfxEcho = echo(sfxG);
    if (!original) ready = Promise.all(['effects', 'ensemble'].map(loadEffects));
    noiseBuf = ac.createBuffer(1, ac.sampleRate * 1.5, ac.sampleRate); const d = noiseBuf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = MR() * 2 - 1;
    crackBuf = ac.createBuffer(1, ac.sampleRate * 2, ac.sampleRate); const k = crackBuf.getChannelData(0); let e = 0; for (let i = 0; i < k.length; i++) { if (MR() < 90 / ac.sampleRate) e = .3 + MR() * .7; k[i] = e * (MR() * 2 - 1); e *= .9965; }      // scattered snaps: fire and electricity
    rumbleBuf = ac.createBuffer(1, ac.sampleRate * 2, ac.sampleRate); const b = rumbleBuf.getChannelData(0); let y = 0; for (let i = 0; i < b.length; i++) { y = (y + .02 * (MR() * 2 - 1)) / 1.02; b[i] = y * 9; }      // deep brown noise: the ground, explosions
    return true;
  }
  // Classic scripts work on file:// and stay outside the release bundle.
  const original = document.currentScript?.hasAttribute('data-original');
  let ready;
  const effects = new Map(), previous = new Map();
  let track, pending, synth, synthEcho;
  function pack(name) {
    return new Promise(resolve => {
      const tag = document.createElement('script');
      tag.src = 'sounds/' + name + '.js';
      tag.onload = tag.onerror = () => { tag.remove(); resolve(tag.bank); };
      document.head.appendChild(tag);
    });
  }
  async function decode(data) {
    const raw = atob(data), bytes = new Uint8Array(raw.length);
    for (let i = 0; i < raw.length; i++) bytes[i] = raw.charCodeAt(i);
    return ac.decodeAudioData(bytes.buffer);
  }
  async function loadEffects(key) {
    const bank = await pack(key);
    for (const [name, takes] of Object.entries(bank || {})) {
      if (!Array.isArray(takes)) continue;
      const buffers = await Promise.all(takes.map(async x => {
        try {
          const buffer = await decode(x);
          // Some decoders retain the MP3 encoder delay. Skip only leading silence.
          const samples = buffer.getChannelData(0);
          let i = 0;
          while (i < samples.length && Math.abs(samples[i]) < .001) i++;
          if (i === samples.length) return null;
          const start = Math.max(0, i - Math.round(buffer.sampleRate * .001));
          const edge = Math.min(Math.round(buffer.sampleRate * .00075), samples.length - start);
          for (let j = 0; j < edge; j++) {
            samples[start + j] *= j / edge;
            samples[samples.length - 1 - j] *= j / edge;
          }
          return {buffer, offset: start / buffer.sampleRate};
        } catch { /* Keep the other takes or use live synthesis. */ }
        return null;
      }));
      if (buffers.some(Boolean)) effects.set(name, buffers.filter(Boolean));
    }
  }
  const soloHowls = new Set(['packHowl', 'alphaHowl', 'howl', 'wolfhowl']);
  let howlUntil = 0;
  function sample(name, volume) {
    const a = effects.get(name);
    if (!a) return false;
    const lastTake = previous.get(name);
    let i = Math.floor(MR() * (a.length - (lastTake != null && a.length > 1 ? 1 : 0)));
    if (a.length > 1 && i >= lastTake) i++;
    previous.set(name, i);
    const src = ac.createBufferSource(), gain = ac.createGain();
    src.buffer = a[i].buffer; if (soloHowls.has(name)) {
      if (ac.currentTime < howlUntil) return true;
      howlUntil = ac.currentTime + src.buffer.duration - a[i].offset;
      src.playbackRate.value = 1;
    } else src.playbackRate.value = PF;
    gain.gain.value = volume;
    src.connect(gain); gain.connect(sfxG); src.start(0, a[i].offset);
    return true;
  }
  function fade(node) {
    const now = ac.currentTime;
    node.gain.cancelScheduledValues(now);
    node.gain.setValueAtTime(node.gain.value, now);
    node.gain.linearRampToValueAtTime(0, now + .08);
  }
  function silence() {
    pending = null; boxRoom = null;
    clearInterval(timer); timer = null;
    if (track) { fade(track.gain); track.src.stop(ac.currentTime + .09); track = null; }
    if (synth) { fade(synth); synth = null; }
  }
  // Indexed by the stage number passed to music(), including the road and lesson.
  const scores = ['grave', 'desert', 'forest', 'cavern', 'lab', 'harvest', 'village', 'harbour',
    'inferno', 'heaven', 'road', 'swamp', 'castle', 'carnival', 'sector', 'tutorial'];
  function scoreKey(index, fight) {
    if (index === 'menu') return null; // Main menu and campaign map use the original live theme.
    const name = scores[index];
    return name && name + (fight && name !== 'tutorial' ? '-boss' : '');
  }
  async function stageMusic(key) {
    const request = pending = {};
    try {
      const data = await pack(key);
      if (!data || pending !== request) return;
      const buffer = await decode(data.audio);
      if (pending !== request || !(data.duration > 0 && data.start >= 0 && data.start + data.duration <= buffer.duration)) return;
      // The half-second prefix is the same music as the tail. Blend the two
      // decodes before the join to remove tiny MP3 and resampling differences.
      const rate = buffer.sampleRate;
      const begin = Math.round(data.start * rate), end = Math.round((data.start + data.duration) * rate);
      const overlap = Math.min(begin, Math.round(.04 * rate));
      for (let channel = 0; channel < buffer.numberOfChannels; channel++) {
        const pcm = buffer.getChannelData(channel);
        for (let j = 1; j <= overlap; j++) {
          pcm[end - j] += (pcm[begin - j] - pcm[end - j]) * (1 - j / overlap);
        }
      }
      const src = ac.createBufferSource(), gain = ac.createGain();
      src.buffer = buffer; src.loop = true;
      src.loopStart = data.start; src.loopEnd = data.start + data.duration;
      src.connect(gain); gain.connect(musG);
      gain.gain.setValueAtTime(0, ac.currentTime);
      gain.gain.linearRampToValueAtTime(1, ac.currentTime + .09);
      src.start(0, src.loopStart);
      silence(); track = {src, gain};
    } catch { /* The live score keeps playing. */ }
  }

  function tone(f, dur, o) {
    o = o || {}; f *= PF; const t = (o.t || ac.currentTime), g = ac.createGain(), os = ac.createOscillator(); os.type = o.type || 'sine'; os.frequency.setValueAtTime(f, t);
    if (o.slide) os.frequency.exponentialRampToValueAtTime(Math.max(20, f + o.slide), t + dur);
    if (o.detune) os.detune.value = o.detune;
    const a = o.attack || 0.005, v = (o.vol == null ? .3 : o.vol) * VF;
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + a); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    let n = os; if (o.lp) { const fl = ac.createBiquadFilter(); fl.type = 'lowpass'; fl.frequency.value = o.lp; os.connect(fl); n = fl; }
    if (o.vib) { const l = ac.createOscillator(), lg = ac.createGain(); l.frequency.value = o.vib; lg.gain.value = f * 0.012; l.connect(lg); lg.connect(os.frequency); l.start(t); l.stop(t + dur + .1); }
    n.connect(g); g.connect(bus); if (o.send) { const s = ac.createGain(); s.gain.value = o.send; g.connect(s); s.connect(bus === synth ? synthEcho : sfxEcho); }
    os.start(t); os.stop(t + dur + 0.05);
  }
  function noise(dur, o) {
    o = o || {}; const t = o.t || ac.currentTime, s = ac.createBufferSource(); s.buffer = o.buf === 'crack' ? crackBuf : o.buf === 'rumble' ? rumbleBuf : noiseBuf; s.loop = true; const pf = PF;
    const f = ac.createBiquadFilter(); f.type = o.type || 'lowpass'; f.frequency.setValueAtTime(Math.min(16000, (o.f || 2000) * pf), t); if (o.slide) f.frequency.exponentialRampToValueAtTime(Math.min(16000, Math.max(40, o.slide * pf)), t + dur);
    f.Q.value = o.q || 0.7; const g = ac.createGain(); const v = (o.vol == null ? .3 : o.vol) * VF; g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + (o.attack || .004)); g.gain.exponentialRampToValueAtTime(bus === synth ? .0001 : Math.max(.0001, v * .012), t + dur); if (bus !== synth) g.gain.linearRampToValueAtTime(0, t + dur + .04);
    s.connect(f); f.connect(g); g.connect(bus); if (o.send) { const q = ac.createGain(); q.gain.value = o.send; g.connect(q); q.connect(bus === synth ? synthEcho : sfxEcho); } s.start(t, MR()); s.stop(t + dur + .06);
  }

  const crackle = (dur, vol, f, o) => noise(dur, Object.assign({ buf: 'crack', type: 'bandpass', f: f || 2400, q: .6, vol }, o));
  const rumble = (dur, vol, f, o) => noise(dur, Object.assign({ buf: 'rumble', f: f || 160, vol }, o));
  const ring = (fs, dur, vol, o) => fs.forEach((f, i) => tone(f, dur * (1 - i * .13), Object.assign({ vol: vol * (1 - i * .18) }, o)));      // struck metal: a few notes that do not fit together
  const at = d => ac.currentTime + d;

  // ---- voices. A throat (two rough tones, one an octave lower, some breath) and a mouth (three resonances that move from vowel to vowel). Nobody says real words: it is the melody and the vowels of the line
  // S = syllables [start, length, pitch at the start, pitch at the end, vowel, vowel it moves to, loudness]; hiss = [start, length, pitch, loudness] for s, sh, t, k
  // o: size (1 = a man, smaller = a bigger throat), sub, breath, growl (how fast it rattles), rattle (how much), drive, jit (cents), vib, send, wide (cents between the two tones), type
  const VOW = { a: [790, 1220, 2600], e: [520, 1800, 2550], i: [310, 2250, 3000], o: [470, 860, 2450], u: [330, 760, 2300], y: [610, 1180, 2450], m: [250, 1000, 2100] };
  function voice(S, o) {
    o = o || {}; const t0 = o.t || ac.currentTime, pf = PF, end = Math.max(...S.map(q => q[0] + q[1])) + .25, G = (v, to) => { const g = ac.createGain(); g.gain.value = v; if (to) g.connect(to); return g; }, k = (o.size || 1) * (1 + (pf - 1) * .5), stop = t0 + end;
    const out = G((o.vol == null ? .5 : o.vol) * VF, bus); if (o.send) G(o.send, sfxEcho) && out.connect(G(o.send, sfxEcho)); const env = G(0), rat = G(1, env), pre = G(1); let post = out;
    if (o.drive) { const w = ac.createWaveShaper(), c = new Float32Array(513); for (let i = 0; i < 513; i++) c[i] = Math.tanh((i / 256 - 1) * o.drive) / Math.tanh(o.drive); w.curve = c; w.oversample = '2x'; w.connect(out); post = w; } env.connect(post);
    const F = [0, 1, 2].map(i => { const f = ac.createBiquadFilter(); f.type = 'bandpass'; f.Q.value = [4.2, 7, 8][i]; pre.connect(f); f.connect(G([1.5, 1.15, .55][i], rat)); return f; }), lo = ac.createBiquadFilter(); lo.type = 'lowpass'; lo.frequency.value = 420 * k; pre.connect(lo); lo.connect(G(o.body == null ? .35 : o.body, rat));
    const jit = G(o.jit || 14), jn = ac.createBufferSource(), jf = ac.createBiquadFilter(); jn.buffer = noiseBuf; jn.loop = true; jf.type = 'lowpass'; jf.frequency.value = 26; jn.connect(jf); jf.connect(G(9, jit)); jn.start(t0, MR()); jn.stop(stop);
    const T = [[o.type || 'sawtooth', 1, .5, -(o.wide || 9)], [o.type || 'sawtooth', 1, .5, o.wide || 9]]; if (o.sub) T.push(['square', .5, o.sub, 0]); if (o.fifth) T.push(['sawtooth', 1.498, o.fifth, 4]);
    for (const [ty, m, v, d] of T) {
      const q = ac.createOscillator(); q.type = ty; q.detune.value = d; jit.connect(q.detune); q.connect(G(v, pre)); if (o.vib) { const l = ac.createOscillator(); l.frequency.value = o.vib; l.connect(G(o.vibd || 40, q.detune)); l.start(t0); l.stop(stop); }
      S.forEach((y, i) => { const a = t0 + y[0]; if (i) q.frequency.setValueAtTime(S[i - 1][3] * m * pf, Math.max(t0, a - .035)); q.frequency[i ? 'linearRampToValueAtTime' : 'setValueAtTime'](y[2] * m * pf, a); q.frequency.linearRampToValueAtTime(y[3] * m * pf, a + y[1]); }); q.start(t0); q.stop(stop);
    }
    if (o.breath) { const n = ac.createBufferSource(); n.buffer = noiseBuf; n.loop = true; n.connect(G(o.breath, pre)); n.start(t0, MR()); n.stop(stop); }
    if (o.growl) { const l = ac.createOscillator(); l.type = 'sawtooth'; l.frequency.value = o.growl; l.connect(G((o.rattle || .4) * .5, rat.gain)); rat.gain.value = 1 - (o.rattle || .4) * .5; l.start(t0); l.stop(stop); }
    env.gain.setValueAtTime(0, t0); S.forEach((y, i) => { const a = t0 + y[0], b = a + y[1], v = y[6] == null ? 1 : y[6], nx = S[i + 1], gap = nx ? nx[0] - y[0] - y[1] : 9; env.gain.linearRampToValueAtTime(v, a + Math.min(.05, y[1] * .3)); env.gain.setValueAtTime(v, b - y[1] * .25); env.gain.linearRampToValueAtTime(gap < .03 ? .25 * v : 0, b + (nx ? Math.min(.03, gap) : .16)); if (gap > .06 && nx) env.gain.setValueAtTime(0, t0 + nx[0]);
      F.forEach((f, j) => { f.frequency[i ? 'linearRampToValueAtTime' : 'setValueAtTime'](VOW[y[4]][j] * k, a + (i ? .02 : 0)); f.frequency.linearRampToValueAtTime(VOW[y[5] || y[4]][j] * k, b); }); });
    (o.hiss || []).forEach(([a, d, f, v]) => noise(d, { t: t0 + a, type: 'bandpass', f: f * k, q: 1.1, vol: v, attack: d * .3, send: o.send }));
  }

  // Every attack has its own sound. Swings are the weapon moving through the air, hits are what it does when it lands.
  const SFX = {
    swordThrow: () => { SFX.slashBig(); SFX.throwBody(); },
    swordSpin: () => SFX.slash(),
    swordCatch: () => SFX.clink(),
    jaggyAir: () => noise(.23, { type: 'bandpass', f: 350, slide: 145, q: .7, vol: .36, attack: .07 }),
    jraculaAir: () => noise(.2, { type: 'bandpass', f: 420, slide: 170, q: .7, vol: .34, attack: .06 }),
    // ---- blades and claws
    // ---- what a blow lands on: a second, softer sound under the one of the weapon
    onFlesh: () => { noise(.07, { f: 620, slide: 170, vol: .5 }); tone(96, .1, { slide: -44, vol: .34 }); },
    onBone: () => { [0, .035, .08].forEach((d, i) => { noise(.022, { t: at(d), type: 'bandpass', f: rnd(1500, 2700), q: 3.5, vol: .5 - i * .12 }); tone(rnd(420, 760), .035, { t: at(d), type: 'triangle', slide: -160, vol: .26 - i * .06 }); }); },
    onMetal: () => { ring([523, 1187, 1864, 2790], .42, .09, { type: 'triangle', send: .1 }); noise(.025, { type: 'highpass', f: 3000, vol: .34 }); },
    onStone: () => { noise(.06, { type: 'bandpass', f: 1050, q: 1.6, vol: .5 }); tone(148, .09, { type: 'triangle', slide: -60, vol: .36 }); [.06, .1, .15].forEach(d => noise(.022, { t: at(d), type: 'bandpass', f: rnd(1500, 3200), q: 3, vol: .16 })); },
    onWood: () => { tone(330, .07, { type: 'triangle', slide: -120, vol: .42 }); tone(505, .045, { type: 'triangle', slide: -150, vol: .24 }); noise(.03, { type: 'bandpass', f: 1150, q: 2.4, vol: .44 }); },
    onSlime: () => { noise(.13, { f: 1000, slide: 190, q: 6, vol: .36 }); tone(130, .13, { slide: 150, vol: .24 }); noise(.05, { t: at(.08), f: 1500, slide: 500, q: 7, vol: .2 }); },
    onCloth: () => { noise(.1, { type: 'bandpass', f: 760, slide: 300, q: .8, vol: .46 }); noise(.16, { t: at(.03), type: 'highpass', f: 3600, vol: .08, attack: .03 }); },
    onGhost: () => { noise(.2, { type: 'bandpass', f: 1500, slide: 520, q: 3, vol: .3, attack: .02, send: .25 }); tone(430, .24, { slide: -190, vib: 9, vol: .13, send: .4 }); },
    onScale: () => { noise(.04, { type: 'bandpass', f: 2100, q: 1.8, vol: .46 }); tone(205, .08, { type: 'square', slide: -90, vol: .16, lp: 900 }); noise(.07, { t: at(.03), f: 800, slide: 220, vol: .3 }); },
    heavyHit: () => { tone(78, .26, { slide: -40, vol: .7 }); noise(.1, { f: 900, slide: 130, vol: .5 }); tone(152, .09, { type: 'triangle', slide: -84, vol: .3 }); },      // under the last blow of a chain
    heft: () => { noise(.26, { type: 'bandpass', f: 210, slide: 780, q: .9, vol: .5, attack: .07 }); tone(74, .22, { slide: 26, vol: .2, attack: .06 }); },      // the weight behind the last swing
    // ---- how it feels to be struck by a Frighter
    blunt: () => { noise(.07, { f: 1100, slide: 210, vol: .5 }); tone(124, .14, { type: 'triangle', slide: -66, vol: .46 }); },
    bluntBig: () => { noise(.13, { f: 900, slide: 110, vol: .56 }); tone(82, .28, { slide: -46, vol: .64 }); rumble(.3, .4, 190, { attack: .004 }); },
    slap: () => { noise(.03, { type: 'bandpass', f: 1700, q: .9, vol: .54 }); noise(.12, { f: 1200, slide: 240, q: 4, vol: .36 }); tone(140, .1, { slide: -50, vol: .28 }); },
    // ---- weapons that used to share a sound with another one
    staffHit: () => { tone(392, .08, { type: 'triangle', slide: -150, vol: .4 }); noise(.045, { type: 'bandpass', f: 1250, q: 2.2, vol: .5 }); tone(118, .12, { slide: -50, vol: .3 }); ring([1760, 2637], .2, .02, { send: .3 }); },
    maul: () => { [0, .026, .052].forEach((d, i) => noise(.085, { t: at(d), type: 'bandpass', f: 1500 - i * 260, slide: 380, q: 1.1, vol: .4 })); tone(108, .15, { type: 'triangle', slide: -58, vol: .4 }); },
    woodSwing: () => { noise(.24, { type: 'bandpass', f: 340, slide: 1050, q: 1.3, vol: .32, attack: .06 }); [0, .07].forEach(d => tone(250, .05, { t: at(d), type: 'triangle', slide: -70, vol: .16 })); },
    katana: () => { noise(.17, { type: 'bandpass', f: 1500, slide: 8200, q: 1.7, vol: .34, attack: .03 }); ring([4186, 5920], .7, .026, { t: at(.03), send: .35 }); },
    wetClaw: () => { noise(.2, { type: 'bandpass', f: 500, slide: 1900, q: 1, vol: .32, attack: .04 }); noise(.15, { t: at(.05), f: 900, slide: 260, q: 6, vol: .24 }); },
    coldClaw: () => { [0, .04].forEach(d => noise(.15, { t: at(d), type: 'bandpass', f: 1500, slide: 4300, q: 2.4, vol: .24, attack: .03, send: .25 })); tone(620, .26, { slide: -240, vib: 8, vol: .07, send: .4 }); },
    ghostBlade: () => { noise(.26, { type: 'bandpass', f: 800, slide: 3800, q: 2, vol: .3, attack: .05, send: .3 }); ring([1480, 2217], .5, .028, { t: at(.05), send: .45 }); },
    slash: () => { noise(.23, { type: 'bandpass', f: 900, slide: 6500, q: 1.1, vol: .34, attack: .04 }); noise(.15, { t: at(.05), type: 'highpass', f: 5200, vol: .12 }); ring([3100, 4370, 5900], .42, .032, { t: at(.05) }); },
    slashBig: () => { noise(.34, { type: 'bandpass', f: 480, slide: 5200, q: .9, vol: .42, attack: .06 }); noise(.16, { t: at(.1), type: 'highpass', f: 4300, vol: .14 }); ring([2200, 3150, 4700, 6100], .6, .036, { t: at(.09), send: .2 }); tone(120, .2, { slide: -60, vol: .2 }); },
    flurry: () => { noise(.09, { type: 'bandpass', f: 1600, slide: 8000, q: 1.2, vol: .24, attack: .015 }); ring([4200, 6100], .16, .02, { t: at(.02) }); },
    dive: () => { noise(.34, { type: 'bandpass', f: 5200, slide: 900, q: 1.6, vol: .26, attack: .05 }); tone(1500, .32, { slide: -900, vol: .05, attack: .05 }); },
    impale: () => { ring([1450, 2310, 3620, 5150], .55, .05, { send: .15 }); noise(.05, { type: 'highpass', f: 2600, vol: .3 }); noise(.3, { f: 900, slide: 80, vol: .45 }); tone(78, .32, { slide: -40, vol: .5 }); },
    unsheathe: () => { noise(.36, { type: 'bandpass', f: 2300, slide: 7600, q: 1.4, vol: .17, attack: .22 }); ring([2637, 3951, 5274, 7040], 1.1, .045, { t: at(.24), send: .4 }); },
    rusty: () => { noise(.17, { type: 'bandpass', f: 700, slide: 4200, q: 1.3, vol: .28, attack: .03 }); ring([2050, 2870, 3990], .16, .024, { t: at(.05), type: 'triangle' }); [0, .045, .08].forEach((d, i) => tone([900, 1240, 760][i], .025, { t: at(d), type: 'square', vol: .05, lp: 3000 })); },
    claw: () => { [0, .034, .068].forEach((d, i) => noise(.13, { t: at(d), type: 'bandpass', f: 2500 + i * 450, slide: 5400, q: 2.2, vol: .34, attack: .01 })); noise(.13, { type: 'bandpass', f: 500, slide: 1300, vol: .13 }); },
    falling: () => { tone(1500, 1.15, { slide: -1240, vol: .12, attack: .3 }); noise(1.15, { type: 'bandpass', f: 1900, slide: 260, q: 1.4, vol: .22, attack: .5 }); rumble(1.2, .3, 120, { attack: .6 }); },
    creak: () => { for (let k = 0; k < 16; k++) tone(150 + 60 * Math.sin(k * .7) + k * 6, .07, { t: at(k * .058), type: 'sawtooth', slide: 24, vol: .07, lp: 900 }); noise(1, { type: 'bandpass', f: 420, slide: 900, q: 6, vol: .16, attack: .3 }); },
    heart: () => { tone(58, .16, { slide: -20, vol: .5 }); tone(50, .2, { t: at(.17), slide: -18, vol: .4 }); },
    bones: () => { [0, .05, .09, .16, .2].forEach((d, i) => { noise(.03, { t: at(d), type: 'bandpass', f: 1300 + i * 420, q: 2.2, vol: .5 }); tone(190 - i * 14, .05, { t: at(d), type: 'triangle', slide: -90, vol: .24 }); }); },
    scream: () => { tone(430, .95, { type: 'sawtooth', slide: 260, vib: 14, vol: .12, lp: 1900, attack: .05, send: .3 }); tone(310, 1.0, { type: 'sawtooth', slide: -120, vib: 19, vol: .12, lp: 1200, attack: .06 }); noise(.9, { type: 'bandpass', f: 1500, slide: 800, q: 1.6, vol: .14, attack: .08 }); },
    tear: () => { crackle(.5, .5, 2600); noise(.4, { type: 'bandpass', f: 900, slide: 3600, q: 1, vol: .4 }); tone(90, .5, { type: 'sawtooth', slide: -40, vib: 22, vol: .24, lp: 500 }); },
    growl: () => { tone(74, .9, { type: 'sawtooth', slide: 40, vib: 26, vol: .3, lp: 620, attack: .1 }); noise(.9, { type: 'bandpass', f: 300, slide: 700, q: 1.4, vol: .24, attack: .15 }); },
    talon: () => { [0, .022, .044].forEach((d, i) => noise(.12, { t: at(d), type: 'bandpass', f: 1500 + i * 500, slide: 6400, q: 1.7, vol: .32, attack: .012 })); noise(.16, { type: 'bandpass', f: 380, slide: 1100, vol: .16, attack: .03 }); },
    cloak: () => { noise(.2, { type: 'bandpass', f: 420, slide: 1700, q: .9, vol: .36, attack: .05 }); noise(.24, { t: at(.13), type: 'bandpass', f: 1500, slide: 360, q: .8, vol: .3, attack: .03 }); },
    squeak: () => { [0, .07, .15].forEach((d, i) => tone(2500 - i * 260, .06, { t: at(d), slide: 900, vol: .09, type: 'triangle' })); [0, .09, .18, .27].forEach(d => noise(.06, { t: at(d), type: 'bandpass', f: 700, q: 1, vol: .22, attack: .02 })); },
    batswarm: () => { for (let k = 0; k < 14; k++) { tone(1900 + (k * 377) % 1300, .07, { t: at(k * .055 + (k % 3) * .012), slide: 800, vol: .055, type: 'triangle' }); noise(.07, { t: at(k * .06), type: 'bandpass', f: 520 + (k * 131) % 500, q: 1, vol: .2, attack: .02 }); } noise(.8, { type: 'bandpass', f: 300, slide: 1300, q: .8, vol: .26, attack: .2 }); },
    grasp: () => { tone(62, .6, { type: 'sawtooth', slide: 70, vib: 16, vol: .2, lp: 520, attack: .1 }); noise(.55, { type: 'bandpass', f: 380, slide: 1500, q: 2.4, vol: .18, attack: .14 }); },
    snatch: () => { tone(240, .4, { type: 'sawtooth', slide: -170, vib: 24, vol: .16, lp: 900 }); noise(.45, { type: 'bandpass', f: 2400, slide: 420, q: 1.8, vol: .24, attack: .02 }); },
    nip: () => { noise(.05, { type: 'bandpass', f: 1900, q: 1.4, vol: .4 }); noise(.16, { t: at(.03), type: 'bandpass', f: 760, slide: 300, q: 2, vol: .3 }); tone(150, .12, { slide: -70, vol: .2 }); },
    gulp: () => { tone(130, .11, { slide: 120, vol: .3 }); tone(230, .1, { t: at(.09), slide: -110, vol: .24 }); noise(.16, { type: 'bandpass', f: 520, slide: 240, q: 3, vol: .3 }); },
    clawBig: () => { [0, .038, .076, .114].forEach((d, i) => noise(.17, { t: at(d), type: 'bandpass', f: 1400 + i * 260, slide: 3500, q: 1.6, vol: .36, attack: .012 })); tone(96, .3, { type: 'sawtooth', slide: -22, vib: 28, vol: .2, lp: 700 }); },
    energySword: () => { [138, 142].forEach(f => tone(f, .32, { type: 'sawtooth', slide: 130, vib: 34, vol: .15, lp: 1900, attack: .03 })); noise(.24, { type: 'bandpass', f: 1100, slide: 5400, q: 1.2, vol: .2, attack: .04 }); ring([1760, 2640], .34, .035, { t: at(.05) }); },
    // ---- dash attacks: something heavy moving fast
    thrust: () => { noise(.26, { type: 'bandpass', f: 1300, slide: 8200, q: 1.5, vol: .36, attack: .07 }); tone(520, .2, { slide: 900, vol: .06, attack: .06 }); ring([2480, 3710, 5230], .5, .04, { t: at(.09), send: .15 }); },
    slide: () => { noise(.38, { type: 'bandpass', f: 2100, slide: 700, q: .7, vol: .3, attack: .03 }); crackle(.36, .7, 1500, { q: .5 }); tone(150, .14, { t: at(.1), slide: -80, vol: .3 }); },
    palm: () => { noise(.2, { type: 'bandpass', f: 320, slide: 2200, q: 1, vol: .36, attack: .06 }); tone(96, .34, { t: at(.08), slide: -50, vol: .4 }); [660, 990, 1490].forEach((f, i) => tone(f, .32, { t: at(.08), slide: -f * .45, vib: 22, vol: .07 - i * .015, send: .25 })); crackle(.22, .7, 3600, { t: at(.08), q: .4 }); },
    charge: () => { [0, .11].forEach(d => { tone(74, .2, { t: at(d), slide: -38, vol: .45 }); noise(.12, { t: at(d), f: 620, slide: 110, vol: .36 }); }); noise(.42, { type: 'bandpass', f: 240, slide: 1250, q: .8, vol: .42, attack: .16 }); tone(92, .4, { type: 'sawtooth', slide: -20, vib: 24, vol: .2, lp: 620, attack: .05 }); },
    // ---- heavy and blunt weapons
    axe: () => { noise(.36, { type: 'bandpass', f: 210, slide: 1250, q: .9, vol: .6, attack: .13 }); tone(68, .34, { slide: 42, vol: .22, attack: .12 }); },
    axeBig: () => { noise(.46, { type: 'bandpass', f: 160, slide: 1100, q: .8, vol: .66, attack: .17 }); tone(56, .44, { slide: 40, vol: .28, attack: .15 }); ring([880, 1370, 2210], .4, .03, { t: at(.2) }); },
    staff: () => { noise(.27, { type: 'bandpass', f: 430, slide: 1750, q: 1.6, vol: .34, attack: .05 }); tone(520, .24, { slide: 240, vib: 9, vol: .05, attack: .04 }); },
    staffBig: () => { noise(.28, { type: 'bandpass', f: 320, slide: 1500, q: 1.3, vol: .4, attack: .08 }); [660, 990].forEach((f, i) => tone(f, .4, { t: at(.08), slide: 330, vib: 9, vol: .05 - i * .015, send: .3 })); },
    rifleSwing: () => { noise(.23, { type: 'bandpass', f: 360, slide: 1500, q: 1.1, vol: .32, attack: .04 }); tone(430, .03, { t: at(.015), type: 'square', vol: .07, lp: 1500 }); },
    fist: () => { noise(.2, { type: 'bandpass', f: 280, slide: 950, q: 1, vol: .32, attack: .04 }); tone(86, .32, { type: 'sawtooth', slide: -16, vib: 13, vol: .14, lp: 430, attack: .03 }); },
    wrap: () => { noise(.17, { type: 'bandpass', f: 1200, slide: 2700, q: .8, vol: .15, attack: .04 }); noise(.22, { type: 'bandpass', f: 300, slide: 620, q: 1, vol: .24, attack: .05 }); },
    tentacle: () => { noise(.2, { f: 750, slide: 180, q: 5, vol: .3 }); tone(185, .22, { slide: -115, vib: 19, vol: .22 }); noise(.1, { t: at(.06), type: 'bandpass', f: 1900, slide: 600, q: 3, vol: .24 }); },
    giant: () => { rumble(.6, .5, 260, { attack: .2 }); noise(.5, { type: 'bandpass', f: 120, slide: 760, q: .8, vol: .55, attack: .2 }); tone(48, .5, { slide: 34, vol: .3, attack: .18 }); },
    ghost: () => { [620, 934].forEach((f, i) => tone(f, .75, { slide: -f * .38, vib: 6, vol: .12 - i * .05, attack: .16, send: .5 })); noise(.55, { type: 'bandpass', f: 1100, slide: 500, q: 3, vol: .12, attack: .15 }); },
    bite: () => { noise(.035, { type: 'bandpass', f: 1700, q: 1.6, vol: .42 }); noise(.03, { t: at(.05), type: 'bandpass', f: 1200, q: 1.6, vol: .34 }); tone(230, .16, { type: 'sawtooth', slide: -110, vib: 32, vol: .16, lp: 1000 }); },
    bark: () => [0, .15].forEach(d => { tone(340, .1, { t: at(d), type: 'sawtooth', slide: -150, vol: .26, lp: 1500 }); noise(.07, { t: at(d), type: 'bandpass', f: 950, q: 1.2, vol: .22 }); }),
    // ---- Juno: short, thin blades, and smoke
    kunai: () => { noise(.12, { type: 'bandpass', f: 1700, slide: 7600, q: 1.5, vol: .34, attack: .02 }); ring([4200, 6100], .16, .02, { t: at(.03) }); },
    kunaiBig: () => { noise(.24, { type: 'bandpass', f: 1100, slide: 7200, q: 1.3, vol: .4, attack: .05 }); noise(.12, { t: at(.06), type: 'highpass', f: 5600, vol: .13 }); ring([3500, 5200, 7000], .4, .03, { t: at(.06) }); },
    nick: () => { noise(.045, { type: 'highpass', f: 3400, vol: .4 }); noise(.09, { t: at(.01), type: 'bandpass', f: 900, slide: 320, q: 1.2, vol: .36 }); ring([5200], .1, .014); },
    starThrow: () => { for (let k = 0; k < 3; k++) noise(.07, { t: at(k * .045), type: 'bandpass', f: 3600 - k * 500, q: 3, vol: .26 - k * .06, attack: .02 }); ring([6200, 7900], .2, .016); },
    starHit: () => { noise(.03, { type: 'highpass', f: 4200, vol: .5 }); noise(.08, { t: at(.01), type: 'bandpass', f: 1200, slide: 500, q: 1.4, vol: .4 }); ring([4700, 6900], .22, .022); },
    kunaiThrow: () => { noise(.2, { type: 'bandpass', f: 700, slide: 5200, q: 1.6, vol: .38, attack: .05 }); ring([3900, 5600], .3, .022, { t: at(.06) }); },
    kunaiLand: () => { noise(.03, { type: 'lowpass', f: 900, vol: .6 }); ring([1900, 3050, 4400], .3, .03); },
    kunaiGrab: () => { noise(.04, { type: 'bandpass', f: 2600, q: 2, vol: .3 }); ring([3400, 5100], .26, .034); },
    blink: () => { noise(.16, { type: 'bandpass', f: 5200, slide: 500, q: 1.2, vol: .36, attack: .01 }); noise(.12, { t: at(.09), type: 'bandpass', f: 600, slide: 4200, q: 1.4, vol: .3, attack: .05 }); },
    jutsu: () => { [0, .16, .32].forEach((d, i) => { noise(.05, { t: at(d), type: 'bandpass', f: 1500, q: 1.6, vol: .34 }); tone([294, 349, 440][i], .5, { t: at(d), vol: .07, type: 'triangle', send: .3 }); }); noise(.5, { t: at(.3), type: 'bandpass', f: 300, slide: 1600, q: 1, vol: .16, attack: .35 }); },
    smoke: () => { noise(.12, { type: 'lowpass', f: 700, vol: .6 }); noise(.55, { t: at(.02), type: 'bandpass', f: 1500, slide: 380, q: .7, vol: .34, attack: .02 }); },
    dashcut: () => { noise(.2, { type: 'bandpass', f: 500, slide: 6800, q: 1.2, vol: .42, attack: .08 }); ring([3300, 4900, 6600], .36, .03, { t: at(.09) }); },
    // ---- Jerome: a heavy book, and what lives in it
    book: () => { noise(.24, { type: 'bandpass', f: 340, slide: 1500, q: 1.1, vol: .4, attack: .05 }); [0, .03, .055].forEach(d => noise(.03, { t: at(.04 + d), type: 'bandpass', f: 2400, q: 1.4, vol: .1 })); tone(784, .3, { t: at(.05), vol: .03, send: .2 }); },      // air, a flutter of pages, a trace of a bell
    bookBig: () => { noise(.3, { type: 'bandpass', f: 260, slide: 1300, q: 1, vol: .46, attack: .09 }); [0, .03, .06, .09].forEach(d => noise(.03, { t: at(.05 + d), type: 'bandpass', f: 2100, q: 1.4, vol: .11 })); [523, 784, 1046].forEach((f, i) => tone(f, .6, { t: at(.12), vol: .05 - i * .012, send: .3 })); },
    faith: () => { noise(.3, { type: 'bandpass', f: 420, slide: 3400, q: 1, vol: .34, attack: .08 }); [392, 523, 784].forEach((f, i) => tone(f, .6, { t: at(.05), slide: f * .02, vib: 6, vol: .1 - i * .02, attack: .04, send: .35 })); tone(90, .3, { t: at(.06), slide: -40, vol: .34 }); },
    soulcall: () => { [523, 659, 988].forEach((f, i) => tone(f, .7, { t: at(i * .03), slide: f * .5, vib: 7, vol: .12 - i * .025, attack: .06, send: .45 })); noise(.55, { type: 'bandpass', f: 700, slide: 4200, q: 1.6, vol: .2, attack: .08 }); },
    chant: () => { [[0, [0, 7, 12]], [.3, [2, 9, 14]], [.6, [4, 7, 16]], [.9, [0, 7, 12]]].forEach(([d, c]) => c.forEach((n, i) => { const f = mtof(50 + n); tone(f, .46, { t: at(d), type: 'sawtooth', vib: 5, vol: .1 - i * .02, lp: 780, attack: .08, send: .4 }); tone(f * 1.004, .46, { t: at(d), vib: 4, vol: .1 - i * .02, attack: .08 }); })); },      // men's voices, four slow notes
    heaven: () => { [[0, 60], [.16, 64], [.32, 67], [.5, 72]].forEach(([d, n]) => { const f = mtof(n); tone(f, d === .5 ? 1.1 : .3, { t: at(d), type: 'sawtooth', vol: .13, lp: 2300, attack: .025 }); tone(f / 2, d === .5 ? 1.1 : .3, { t: at(d), type: 'square', vol: .05, lp: 1200, attack: .025 }); }); [60, 64, 67, 72, 76].forEach((n, i) => tone(mtof(n), 1.7, { t: at(.5), vib: 5, vol: .06 - i * .006, attack: .3, send: .5 })); noise(1.4, { type: 'highpass', f: 5200, vol: .05, attack: .6 }); },      // a trumpet call, then the choir
    // ---- what a hit sounds like
    thump: () => { noise(.09, { f: 1300, slide: 260, vol: .5 }); tone(118, .17, { type: 'triangle', slide: -62, vol: .44 }); noise(.05, { t: at(.012), type: 'bandpass', f: 2300, q: 1.2, vol: .16 }); },
    // ---- the guard, criticals, and the Special attacks of v59
    guard: () => { noise(.035, { type: 'highpass', f: 2600, vol: .5 }); ring([1480, 2210, 3390, 4870], .42, .05, { send: .16 }); tone(190, .09, { type: 'triangle', slide: -90, vol: .34 }); noise(.09, { type: 'bandpass', f: 900, slide: 300, q: 1.1, vol: .3 }); },
    guardSoft: () => { noise(.1, { type: 'lowpass', f: 1100, vol: .6 }); tone(150, .13, { type: 'triangle', slide: -80, vol: .5 }); noise(.05, { type: 'bandpass', f: 1900, q: 1.2, vol: .24 }); },
    crit: () => { noise(.04, { type: 'highpass', f: 3800, vol: .6 }); noise(.2, { type: 'bandpass', f: 5200, slide: 900, q: 1.1, vol: .42 }); tone(210, .26, { type: 'sawtooth', slide: -160, vol: .34, lp: 1500 }); tone(64, .3, { slide: -26, vol: .7 }); ring([2790, 4180, 5570], .5, .05, { t: at(.015), send: .25 }); noise(.14, { t: at(.05), type: 'lowpass', f: 700, vol: .5 }); },
    goldblade: () => { ring([880, 1320, 1760, 2640], .8, .045, { send: .35 }); noise(.4, { type: 'bandpass', f: 1200, slide: 5200, q: 1.6, vol: .16, attack: .12 }); tone(440, .42, { type: 'triangle', slide: 440, vol: .12, attack: .06 }); },
    goldcut: () => { noise(.42, { type: 'bandpass', f: 700, slide: 6200, q: .9, vol: .42, attack: .04 }); ring([1174, 1760, 2349, 3520], .9, .05, { t: at(.05), send: .4 }); tone(98, .32, { slide: -46, vol: .5 }); noise(.2, { t: at(.08), type: 'highpass', f: 5000, vol: .16 }); },
    kickwhirl: () => { noise(.24, { type: 'bandpass', f: 380, slide: 1500, q: 1.1, vol: .5, attack: .07 }); tone(110, .12, { t: at(.09), type: 'triangle', slide: -40, vol: .24 }); },
    lightbeam: () => { ring([1046, 1568, 2093, 3136], 1, .05, { send: .45 }); tone(523, .55, { type: 'sawtooth', slide: 60, vol: .12, lp: 2600, attack: .02 }); tone(784, .55, { type: 'triangle', slide: 90, vol: .16, attack: .02 }); noise(.5, { type: 'bandpass', f: 3200, slide: 5200, q: 1.2, vol: .22, attack: .02 }); tone(74, .4, { slide: -20, vol: .4 }); },
    holybolt: () => { tone(988, .16, { type: 'triangle', slide: -420, vol: .3 }); ring([1976, 2960], .3, .035, { send: .2 }); noise(.13, { type: 'bandpass', f: 2400, slide: 900, q: 1.4, vol: .2 }); },
    blowdart: () => { noise(.09, { type: 'bandpass', f: 1500, slide: 4200, q: 1.3, vol: .6, attack: .008 }); tone(420, .07, { type: 'triangle', slide: -230, vol: .24 }); noise(.12, { t: at(.05), type: 'highpass', f: 4600, vol: .1 }); },
    dartHit: () => { noise(.03, { type: 'highpass', f: 3600, vol: .45 }); tone(260, .1, { type: 'triangle', slide: -150, vol: .3 }); noise(.32, { t: at(.05), type: 'bandpass', f: 2100, slide: 800, q: 3.2, vol: .2, attack: .04 }); },
    // ---- v60
    tornado: () => { noise(1, { type: 'bandpass', f: 320, slide: 1500, q: .9, vol: .6, attack: .12 }); noise(.8, { t: at(.08), type: 'bandpass', f: 900, slide: 260, q: 2.2, vol: .4, attack: .1 }); tone(70, .6, { slide: 40, vol: .3, attack: .06 }); },
    gustHit: () => { noise(.16, { type: 'bandpass', f: 700, slide: 260, q: .9, vol: .6 }); tone(120, .14, { slide: -60, vol: .4 }); },
    nature: () => { ring([523, 784, 1046, 1568], .9, .05, { send: .4 }); noise(.7, { type: 'bandpass', f: 2600, slide: 4200, q: 1.1, vol: .18, attack: .1 }); noise(.4, { t: at(.2), type: 'highpass', f: 4200, vol: .1, attack: .06 }); tone(262, .6, { type: 'triangle', slide: 130, vol: .2, attack: .05 }); },
    spiritGuard: () => { ring([1175, 1760, 2637, 3520], .8, .07, { send: .35 }); tone(220, .2, { type: 'triangle', slide: -60, vol: .4 }); noise(.05, { type: 'highpass', f: 3000, vol: .4 }); },
    dreamer: () => { tone(58, .9, { slide: 26, vol: .6, attack: .05 }); tone(87, .8, { type: 'sawtooth', slide: -22, vol: .18, lp: 500, attack: .06 }); noise(.7, { type: 'bandpass', f: 420, slide: 170, q: 2.4, vol: .4, attack: .08 }); ring([932, 1109], .6, .035, { t: at(.16), send: .5 }); },
    stoneHum: () => { tone(110, .85, { type: 'sawtooth', slide: 330, vol: .16, lp: 1400, attack: .2 }); ring([1318, 1975], .8, .04, { t: at(.3), send: .4 }); noise(.8, { type: 'bandpass', f: 700, slide: 3600, q: 2, vol: .16, attack: .4 }); },
    stoneBurst: () => { noise(.06, { type: 'highpass', f: 2400, vol: .7 }); ring([1568, 2349, 3136, 4186, 5274], 1.2, .07, { send: .5 }); tone(74, .8, { slide: -40, vol: .8 }); noise(.6, { type: 'lowpass', f: 1600, slide: 200, vol: .6 }); noise(.5, { t: at(.08), type: 'highpass', f: 5200, vol: .16, attack: .03 }); },
    hammerHit: () => { ring([740, 1480, 2217], .4, .06, { send: .2 }); tone(130, .13, { type: 'triangle', slide: -60, vol: .5 }); noise(.04, { type: 'bandpass', f: 1800, q: 1, vol: .4 }); },
    shroud: () => { noise(.35, { type: 'bandpass', f: 900, slide: 260, q: 1.6, vol: .4, attack: .06 }); tone(196, .3, { slide: -80, vol: .14, attack: .04 }); },
    holyhit: () => { noise(.1, { type: 'bandpass', f: 1700, slide: 5200, q: .9, vol: .24 }); ring([1318, 1976, 2637], .34, .05, { send: .15 }); tone(150, .1, { type: 'triangle', slide: -70, vol: .24 }); },
    hit: () => { noise(.12, { f: 1800, slide: 300, vol: .35 }); tone(130, .14, { type: 'square', slide: -70, vol: .22, lp: 600 }); },
    cut: () => { noise(.05, { type: 'highpass', f: 3200, vol: .32 }); noise(.13, { type: 'bandpass', f: 1500, slide: 480, q: .8, vol: .42 }); tone(168, .11, { type: 'triangle', slide: -90, vol: .28 }); },
    rake: () => { [0, .03].forEach(d => noise(.1, { t: at(d), type: 'bandpass', f: 2500, slide: 700, q: 1, vol: .34 })); tone(150, .1, { type: 'triangle', slide: -80, vol: .26 }); },
    chop: () => { noise(.18, { f: 2400, slide: 240, vol: .5 }); tone(86, .25, { slide: -46, vol: .5 }); ring([910, 1430], .2, .035); },
    crack: () => { noise(.06, { type: 'bandpass', f: 950, q: 1.4, vol: .5 }); tone(200, .1, { type: 'triangle', slide: -110, vol: .36 }); noise(.1, { f: 700, slide: 200, vol: .26 }); },
    thunk: () => { noise(.05, { type: 'bandpass', f: 1150, q: 1.2, vol: .46 }); tone(245, .08, { type: 'triangle', slide: -125, vol: .34 }); },
    pock: () => { noise(.045, { type: 'highpass', f: 2100, vol: .3 }); tone(330, .08, { type: 'square', slide: -240, vol: .24, lp: 1300 }); },
    fizz: () => { noise(.15, { type: 'highpass', f: 3600, slide: 1500, vol: .15 }); tone(1250, .14, { slide: -850, vib: 45, vol: .16 }); },
    burn: () => { noise(.22, { type: 'bandpass', f: 1900, slide: 600, q: .7, vol: .3 }); crackle(.25, .5, 2600); },
    // ---- shots and throws
    rifle: () => { noise(.07, { f: 9000, slide: 1500, vol: .5 }); noise(.36, { f: 1900, slide: 150, vol: .38 }); tone(132, .18, { slide: -86, vol: .45 }); noise(.5, { t: at(.09), f: 720, slide: 160, vol: .1, send: .3 }); },
    machinegun: () => { noise(.05, { f: 7200, slide: 1200, vol: .42 }); tone(155, .08, { type: 'square', slide: -95, vol: .28, lp: 750 }); tone(2350, .05, { t: at(.05), slide: -300, vol: .02 }); },
    lever: () => { [[0, 2300, 310], [.14, 1500, 240], [.34, 2600, 360]].forEach(([d, f, g]) => { noise(.035, { t: at(d), type: 'bandpass', f, q: 2.6, vol: .5 }); tone(g, .03, { t: at(d), type: 'square', vol: .12, lp: 1700 }); }); },
    crossbow: () => { noise(.03, { type: 'bandpass', f: 1900, q: 2, vol: .5 }); tone(196, .14, { type: 'triangle', slide: -115, vol: .4 }); noise(.17, { t: at(.02), type: 'bandpass', f: 2700, slide: 850, q: 1, vol: .16 }); },
    bow: () => { tone(158, .3, { type: 'triangle', slide: -12, vib: 24, vol: .26 }); tone(316, .16, { type: 'triangle', slide: -20, vib: 24, vol: .1 }); noise(.2, { t: at(.02), type: 'bandpass', f: 3200, slide: 1500, q: 1.2, vol: .13 }); },
    bolt: () => { tone(980, .18, { slide: -520, vol: .2, vib: 40 }); tone(1500, .1, { type: 'triangle', slide: -700, vol: .1 }); noise(.12, { type: 'highpass', f: 4200, vol: .06 }); },
    lob: () => { noise(.24, { type: 'bandpass', f: 280, slide: 1000, q: 1, vol: .34, attack: .07 }); tone(118, .13, { type: 'sawtooth', slide: -22, vol: .14, lp: 480 }); },
    grenade: () => { ring([2900, 4300], .1, .06); noise(.025, { type: 'bandpass', f: 2600, q: 2.4, vol: .3 }); noise(.22, { t: at(.05), type: 'bandpass', f: 420, slide: 1500, q: 1.1, vol: .3, attack: .06 }); },
    rockHit: () => { noise(.13, { f: 950, slide: 190, vol: .42 }); tone(105, .12, { slide: -50, vol: .3 }); [.05, .1, .14].forEach(d => noise(.03, { t: at(d), type: 'bandpass', f: rnd(700, 1700), q: 2, vol: .16 })); },
    whip: () => { noise(.18, { type: 'bandpass', f: 800, slide: 4600, q: 2, vol: .3, attack: .08 }); noise(.03, { t: at(.17), type: 'highpass', f: 2800, vol: .34 }); },
    grab: () => { tone(900, .25, { slide: -600, vol: .14, vib: 18 }); noise(.2, { type: 'bandpass', f: 1500, vol: .16 }); },
    // ---- fire
    fireSmall: () => { noise(.3, { type: 'bandpass', f: 650, slide: 2400, q: 1, vol: .32, attack: .03 }); tone(185, .22, { type: 'sawtooth', slide: 140, vol: .1, lp: 900 }); crackle(.3, .4, 2600); },
    fireball: () => { noise(.5, { f: 300, slide: 2300, vol: .55, attack: .07 }); rumble(.5, .5, 220); tone(82, .45, { slide: 50, vol: .26 }); crackle(.6, .6, 2200, { attack: .05 }); },
    flames: () => { noise(.55, { f: 1300, slide: 900, vol: .3, attack: .12 }); rumble(.55, .4, 260, { attack: .1 }); crackle(.55, .7, 2400, { attack: .1 }); },
    pillar: () => { rumble(.7, .7, 200); noise(.6, { f: 220, slide: 3000, vol: .4, attack: .06 }); tone(52, .55, { slide: 58, vol: .4 }); crackle(.7, .6, 1900); },
    boom: () => { noise(.06, { f: 6500, slide: 1500, vol: .45 }); tone(96, .6, { slide: -60, vol: .55 }); rumble(1, .9, 300); noise(.6, { f: 1500, slide: 80, vol: .4 }); crackle(.8, .5, 1700, { t: at(.08) }); },
    // ---- lightning, ice, earth, wind and water
    zap: () => { crackle(.34, 1.1, 3400, { q: .4 }); tone(118, .26, { type: 'square', vib: 58, vol: .13, lp: 2600 }); tone(1900, .12, { type: 'sawtooth', slide: -1500, vol: .08, lp: 5000 }); },
    electricDash: () => { noise(.3, { type: 'bandpass', f: 700, slide: 6200, q: 1, vol: .28 }); crackle(.36, 1.2, 3900, { q: .4 }); tone(160, .24, { type: 'square', slide: 260, vib: 60, vol: .12, lp: 3200 }); },
    strike: () => { noise(.09, { type: 'highpass', f: 1300, vol: .5 }); crackle(.4, 1.2, 3000, { q: .4 }); noise(1.1, { f: 2300, slide: 80, vol: .42, attack: .02 }); rumble(1.4, .9, 240, { attack: .03 }); tone(62, .9, { slide: -32, vol: .4 }); },
    thunder: () => { noise(.25, { f: 2600, slide: 400, vol: .3 }); noise(2.6, { f: 420, slide: 50, vol: .55, attack: .05 }); tone(48, 2.2, { slide: -20, vol: .4, attack: .1 }); },
    hurl: () => { crackle(.5, 1.2, 2900, { q: .4 }); noise(.45, { type: 'bandpass', f: 300, slide: 3600, q: .9, vol: .42, attack: .1 }); tone(92, .4, { type: 'sawtooth', slide: 190, vib: 46, vol: .2, lp: 1800 }); },
    quake: () => { rumble(2, 1.3, 150, { attack: .05 }); tone(44, 1.7, { slide: -14, vib: 9, vol: .5 }); noise(.18, { f: 1400, slide: 120, vol: .6 }); noise(1.7, { type: 'bandpass', f: 330, slide: 190, q: .8, vol: .5, attack: .06 }); for (let i = 0; i < 7; i++) noise(.09, { t: at(rnd(.12, 1.3)), type: 'bandpass', f: rnd(260, 900), q: 1.6, vol: rnd(.2, .42) }); },
    blizzard: () => { noise(2.6, { type: 'bandpass', f: 640, slide: 1700, q: 3, vol: .42, attack: .8 }); noise(2, { type: 'highpass', f: 5200, vol: .07, attack: .4 }); [0, 7, 12, 19].forEach((n, i) => tone(mtof(84 + n), .8, { t: at(i * .07), vol: .1, send: .35 })); },
    frost: () => { [0, 5].forEach((n, i) => tone(mtof(rnd(91, 98) + n), .28, { t: at(i * .05), vol: .05, send: .2 })); noise(.16, { type: 'highpass', f: 6000, vol: .06 }); },
    tide: () => { noise(2.6, { f: 300, slide: 1500, vol: .5, attack: .7 }); tone(42, 2.4, { slide: 14, vol: .4, attack: .5 }); },
    slam: () => { tone(60, .6, { slide: -35, vol: .6 }); noise(.5, { f: 1100, slide: 120, vol: .6 }); rumble(.5, .5, 200); },
    // ---- magic
    cast: () => { [330, 495].forEach((f, i) => tone(f, .55, { slide: f * 2, vib: 8, vol: .13 - i * .04, attack: .2, send: .3 })); noise(.5, { type: 'bandpass', f: 800, slide: 4300, q: 1.5, vol: .13, attack: .26 }); },
    soul: () => { [420, 633].forEach((f, i) => tone(f, .55, { slide: f * .9, vib: 7, vol: .17 - i * .06, attack: .05, send: .4 })); noise(.4, { type: 'bandpass', f: 1300, slide: 2600, q: 2, vol: .1, attack: .14 }); },
    spit: () => { noise(.26, { f: 620, slide: 1500, q: 6, vol: .26, attack: .05 }); [0, .07, .13, .2].forEach((d, i) => tone(210 + i * 85, .09, { t: at(d), slide: 190, vol: .13 })); tone(74, .4, { slide: 36, vib: 11, vol: .24, attack: .05 }); },
    sunCharge: () => { [220, 331].forEach(f => tone(f, 1, { type: 'sawtooth', slide: f * 2.6, vol: .08, lp: 2200, attack: .75 })); noise(1, { type: 'bandpass', f: 900, slide: 5200, q: 2, vol: .14, attack: .8 }); },
    sunbeam: () => { [220, 277, 330, 441].forEach(f => tone(f, .75, { type: 'sawtooth', vol: .09, lp: 3000, vib: 11 })); noise(.6, { type: 'highpass', f: 2800, vol: .2 }); tone(70, .6, { slide: -30, vol: .5 }); rumble(.8, .6, 260); },
    summon: () => { tone(110, .9, { type: 'sawtooth', slide: 90, vol: .2, lp: 700, attack: .3 }); tone(165, .9, { slide: 120, vol: .2, attack: .3 }); noise(.8, { type: 'bandpass', f: 400, slide: 1800, vol: .12, attack: .4 }); },
    laugh: () => { [0, .2, .39, .57, .75, .94].forEach((d, i) => { const f = [196, 185, 170, 155, 140, 118][i]; tone(f, .2, { t: at(d), type: 'sawtooth', slide: -34, vol: .3, lp: 1150, attack: .025, send: .45 }); tone(f / 2, .22, { t: at(d), type: 'square', slide: -14, vol: .1, lp: 600, attack: .03 }); noise(.09, { t: at(d), type: 'bandpass', f: 1500, slide: 700, q: 1.4, vol: .16, send: .3 }); }); },
    rain: () => { noise(5.4, { type: 'highpass', f: 2600, slide: 2000, vol: .13, attack: .7 }); noise(5.4, { type: 'bandpass', f: 900, q: .6, vol: .12, attack: .6 }); crackle(5, .3, 3600, { attack: .8 }); rumble(1.8, .55, 170, { attack: .2 }); },
    gale: () => { noise(.95, { type: 'bandpass', f: 380, slide: 2400, q: .9, vol: .5, attack: .1 }); noise(.7, { type: 'highpass', f: 2600, vol: .1, attack: .12 }); tone(210, .8, { type: 'sawtooth', slide: 190, vol: .16, lp: 1100, attack: .06, vib: 9 }); rumble(.7, .5, 220); },
    ray: () => { [196, 294, 392, 588].forEach(f => tone(f, .8, { type: 'sawtooth', vol: .08, lp: 2600, vib: 16 })); tone(1500, .3, { slide: -1100, vol: .14 }); noise(.7, { type: 'bandpass', f: 2600, slide: 900, q: 1.2, vol: .26 }); tone(66, .7, { slide: -24, vol: .5 }); },
    laser: () => { tone(98, .5, { type: 'sawtooth', slide: 5, vol: .13, lp: 900, attack: .06 }); tone(392, .5, { type: 'sawtooth', slide: -10, vol: .045, lp: 2600, attack: .06, vib: 22 }); noise(.5, { type: 'bandpass', f: 1900, slide: 1500, q: 1.6, vol: .15, attack: .06 }); crackle(.5, .3, 2600, { attack: .05 }); },
    firebeam: () => { noise(1.3, { type: 'bandpass', f: 700, slide: 1500, q: .6, vol: .5, attack: .05 }); rumble(1.3, .8, 260, { attack: .03 }); crackle(1.2, .6, 1700, { attack: .04 }); voice([[0, 1.1, 74, 58, 'o', 'a']], { size: .6, growl: 27, rattle: .7, sub: .4, drive: 3, vol: .3, send: .3 }); },
    firehum: () => { noise(.55, { type: 'bandpass', f: 900, slide: 640, q: .5, vol: .34, attack: .1 }); rumble(.55, .5, 220, { attack: .08 }); crackle(.55, .5, 1900, { attack: .06 }); },
    boltcharge: () => { for (let k = 0; k < 9; k++) crackle(.09 + k * .012, .14 + k * .035, 1900 + k * 330, { t: at(k * .115) }); tone(62, 1.1, { type: 'sawtooth', slide: 74, vib: 31, vol: .16, lp: 700, attack: .5 }); tone(310, 1.1, { type: 'sawtooth', slide: 560, vib: 24, vol: .045, lp: 2600, attack: .7 }); },
    // ---- the bosses speak
    sayHulk: () => { rumble(1.7, .5, 200, { attack: .05 }); voice([[.05, .12, 84, 96, 'u', 'o', .7], [.17, 1.0, 132, 118, 'y', 'e'], [1.17, .52, 118, 66, 'e', 'i', .85]], { size: .80, growl: 31, rattle: .75, sub: .45, breath: .5, drive: 3.4, jit: 60, vol: .75, send: .25, hiss: [[0, .06, 900, .3], [1.62, .3, 5200, .3]] }); },
    sayPharaoh: () => { const S = [[0, .17, 108, 104, 'u'], [.2, .14, 104, 110, 'i'], [.37, .15, 112, 106, 'i'], [.55, .16, 104, 100, 'y'], [.82, .34, 124, 112, 'o', 'y'], [1.18, .2, 106, 100, 'i'], [1.44, .34, 142, 128, 'a'], [1.8, .16, 116, 108, 'i'], [2.0, .62, 104, 74, 'a', 'i']]; voice(S, { size: .88, sub: .25, fifth: .22, breath: .25, vol: .62, send: .75, jit: 10, wide: 14, hiss: [[1.34, .12, 5600, .2], [1.9, .1, 5200, .15], [2.56, .3, 5600, .2]] }); voice(S.map(q => [q[0] + .03, q[1], q[2] / 2, q[3] / 2, q[4], q[5], .8]), { size: .7, breath: 1.4, growl: 19, rattle: .4, vol: .32, send: .8 }); ring([740, 1110, 1480], 2.4, .02, { send: .6 }); },
    sayMurderer: () => { const S = [[0, .3, 88, 84, 'u'], [.34, .22, 84, 88, 'i'], [.6, .3, 86, 80, 'i'], [1.0, .16, 90, 88, 'a'], [1.2, .42, 98, 82, 'a', 'i'], [1.7, .18, 84, 86, 'a'], [1.92, .4, 92, 78, 'i', 'o'], [2.42, .16, 82, 80, 'u'], [2.6, .3, 86, 76, 'a', 'i'], [2.94, .7, 90, 56, 'e', 'o']]; voice(S, { size: .72, sub: .5, breath: 1.1, growl: 24, rattle: .4, jit: 14, wide: 20, vol: .7, send: .6, drive: 1.6 }); },
    sayWoman: () => voice([[0, .1, 420, 470, 'e'], [.1, .5, 520, 380, 'e', 'u']], { size: 1.22, breath: .7, vib: 9, vibd: 60, jit: 60, vol: .55, send: .5 }),
    sayTeacher: () => voice([[0, .16, 118, 124, 'a'], [.22, .2, 128, 112, 'o'], [.5, .16, 120, 126, 'e'], [.74, .34, 116, 92, 'a', 'o']], { size: 1.1, breath: .4, vib: 5, vibd: 14, jit: 14, vol: .5, send: .12, body: .3 }),
    sayPilgrim: () => voice([[0, .2, 150, 158, 'a'], [.3, .3, 170, 146, 'a', 'o'], [.75, .24, 152, 160, 'o'], [1.05, .3, 166, 140, 'u'], [1.6, .3, 156, 170, 'a'], [2.0, .3, 172, 148, 'i'], [2.45, .7, 158, 116, 'a', 'i']], { size: 1.0, breath: .7, vib: 6, vibd: 40, jit: 30, vol: .5, send: .35, body: .2 }),
    sayDealer: () => voice([[0, .16, 168, 190, 'i'], [.22, .22, 196, 170, 'o'], [.5, .3, 184, 210, 'u'], [.95, .16, 176, 190, 'e'], [1.2, .4, 220, 168, 'a', 'o'], [1.75, .2, 178, 196, 'e'], [2.05, .2, 190, 200, 'a'], [2.35, .6, 196, 268, 'a', 'i']], { size: .98, breath: .35, vib: 5, vibd: 30, jit: 14, vol: .5, send: .25, body: .3 }),
    witchlaugh: () => { voice([0, .15, .29, .42, .54, .65, .76, .88].map((d, i) => [d, .1, 400 - i * 22, 300 - i * 16, i % 2 ? 'i' : 'e', 'a']), { size: 1.22, growl: 39, rattle: .55, breath: .9, jit: 40, drive: 1.7, vol: .5, send: .7 }); },
    sayWitch: () => { const W_ = [[0, .16, 'a'], [.2, .16, 'u'], [.5, .16, 'a'], [.7, .16, 'u'], [1.0, .3, 'o'], [1.38, .1, 'a'], [1.52, .16, 'a'], [1.74, .3, 'u'], [2.3, .16, 'a'], [2.5, .26, 'a'], [2.84, .24, 'e'], [3.12, .1, 'u'], [3.28, .3, 'o'], [3.64, .16, 'u'], [3.86, .22, 'a'], [4.12, .42, 'u']]; voice(W_.map(([t, d, v], i) => [t, d, 292 + 46 * Math.sin(i * 1.9), 250 + 40 * Math.sin(i * 2.6 + 1) - (i > 13 ? 60 : 0), v, i % 3 ? v : 'i']), { size: 1.2, growl: 36, rattle: .6, breath: .8, jit: 60, vib: 7, vibd: 50, drive: 1.6, vol: .55, send: .45, hiss: [[1.5, .08, 4200, .16], [3.1, .1, 5200, .18], [3.8, .1, 5600, .2]] }); },
    sayBaron: () => { const S = [[0, .22, 118, 112, 'a'], [.28, .3, 122, 110, 'u'], [.66, .34, 114, 108, 'i'], [1.1, .2, 112, 120, 'u'], [1.36, .4, 128, 112, 'e'], [1.84, .26, 112, 104, 'a', 'i'], [2.2, .36, 124, 108, 'o'], [2.62, .7, 112, 78, 'u']]; voice(S, { size: .84, sub: .3, breath: .5, vib: 4.6, vibd: 16, jit: 8, vol: .62, send: .8, drive: 1.2 }); voice(S, { size: 1.05, breath: 2.6, type: 'sine', body: 0, vol: .2, send: 1 }); },
    ribbit: () => { for (const d of [0, .13]) voice([[d, .1, 150, 230, 'o', 'a']], { size: 1.1, growl: 62, rattle: .7, drive: 1.6, vol: .5 }); }, bellToll: () => { [1, 2.0, 2.41, 3.0, 4.2, 5.4].forEach((m, i) => tone(147 * m, 3.4 - i * .45, { type: 'sine', vol: .30 / (1 + i * .5), slide: -1.2 * m, send: .7 })); noise(.04, { type: 'bandpass', f: 1900, q: .8, vol: .35 }); },
    hexed: () => { [0, .07, .15, .24].forEach((d, i) => tone(520 - i * 90, .2, { t: at(d), type: 'triangle', slide: 240, vib: 16, vol: .16, send: .5 })); noise(.3, { type: 'bandpass', f: 1500, slide: -900, q: 2, vol: .2, send: .4 }); tone(120, .5, { slide: 60, vib: 9, vol: .18 }); }, shieldBounce: () => { [1, 2.7, 4.3].forEach((m, i) => tone(310 * m, .34 - i * .08, { type: 'triangle', vol: .24 / (1 + i), slide: -20, send: .3 })); noise(.05, { type: 'highpass', f: 3200, vol: .3 }); },
    // ---- v72: the carnival
    clownlaugh: () => { voice([0, .13, .25, .37, .5, .64].map((d, i) => [d, .1, 250 + i * 16, 210 + i * 10, 'a', i % 2 ? 'o' : 'a']), { size: 1.0, growl: 26, rattle: .3, breath: .7, vol: .4, send: .4 }); }, clownmad: () => { voice([[0, .18, 210, 520, 'o', 'i'], [.18, .5, 520, 150, 'a', 'a']], { size: .8, growl: 41, rattle: .85, sub: .4, breath: 1.2, drive: 3, jit: 80, vol: .5, send: .4 }); noise(.3, { type: 'bandpass', f: 900, slide: 3600, q: 1.4, vol: .26, attack: .05 }); },
    jingle: () => { [0, .06, .13, .22].forEach((d, i) => ring([3300 + 420 * (i % 3), 5100 + 300 * i], .14, .04, { t: at(d), type: 'sine' })); }, boxhop: () => { noise(.05, { type: 'bandpass', f: 760, q: 1.6, vol: .5 }); tone(168, .09, { type: 'triangle', slide: -80, vol: .4 }); noise(.04, { t: at(.07), type: 'bandpass', f: 1500, q: 2, vol: .3 }); },
    boing: () => { [0, .1, .19, .27, .34].forEach((d, i) => tone(190 + 40 * i, .13, { t: at(d), type: 'triangle', slide: (i % 2 ? -110 : 190) * (1 - i * .15), vol: .34 - i * .05 })); noise(.06, { type: 'highpass', f: 2400, vol: .3 }); voice([[.05, .4, 300, 640, 'a', 'i']], { size: 1.1, growl: 57, rattle: .8, breath: 1.2, drive: 2.4, jit: 60, vol: .36, send: .3 }); },
    dolllaugh: () => { voice([0, .24, .47, .69, .9, 1.1, 1.3].map((d, i) => [d, .17, 176 - i * 5, 138 - i * 6, 'a', 'a']), { size: .92, growl: 21, rattle: .55, breath: .5, sub: .3, drive: 1.8, jit: 30, vol: .55, send: .5 }); for (let k = 0; k < 7; k++) noise(.02, { t: at(k * .21), type: 'bandpass', f: 1300, q: 3, vol: .4 }); }, clack: () => { noise(.03, { type: 'bandpass', f: 1250, q: 3, vol: .6 }); tone(410, .05, { type: 'triangle', slide: -160, vol: .34 }); noise(.03, { t: at(.06), type: 'bandpass', f: 900, q: 3, vol: .4 }); },
    sayTux: () => voice([[0, .14, 236, 250, 'i'], [.16, .3, 270, 230, 'o'], [.5, .36, 300, 260, 'i'], [.98, .3, 262, 330, 'a', 'i'], [1.3, .62, 350, 210, 'e', 'a']], { size: 1.06, breath: .8, vib: 8, vibd: 34, jit: 60, drive: 1.6, vol: .55, send: .4 }),
    acid: () => { noise(.9, { type: 'bandpass', f: 1800, slide: -700, q: .9, vol: .24, attack: .05 }); for (let k = 0; k < 8; k++) tone(150 + 60 * ((k * 5) % 7), .08, { t: at(.05 + k * .1), slide: 130, vol: .1 }); }, wingbeat: () => { noise(.22, { type: 'lowpass', f: 420, slide: -240, vol: .4, attack: .06 }); noise(.4, { type: 'bandpass', f: 3400, slide: -1800, q: .7, vol: .10, attack: .1 }); }, dodge: () => { noise(.16, { type: 'bandpass', f: 2600, slide: 2600, q: 1.4, vol: .24, attack: .02 }); tone(1320, .3, { type: 'sine', slide: 420, vol: .1, send: .6 }); },
    sayOldman: () => voice([[0, .16, 205, 214, 'u'], [.2, .3, 236, 210, 'u', 'y'], [.62, .16, 196, 190, 'a'], [.82, .3, 224, 206, 'y'], [1.16, .5, 218, 150, 'i', 'y']], { size: 1.08, breath: .8, vib: 7.5, vibd: 95, jit: 80, growl: 43, rattle: .35, vol: .62, send: .2, body: .15, hiss: [[.15, .1, 3000, .16], [.72, .05, 2400, .2], [1.12, .05, 1500, .18]] }),
    sayCount: () => { const S = [[0, .26, 118, 128, 'o'], [.34, .5, 142, 106, 'y'], [1.0, .42, 124, 132, 'e'], [1.52, .85, 146, 84, 'i']]; voice(S, { size: .94, sub: .2, breath: .3, vib: 5, vibd: 22, vol: .6, send: .55, jit: 8, hiss: [[.3, .05, 700, .2], [.9, .14, 6200, .26], [1.4, .16, 6400, .3], [2.34, .08, 4200, .28]] }); voice(S, { size: 1.15, breath: 2.4, type: 'sine', body: 0, vol: .16, send: .9 }); },
    sayDreamer: () => {      // several mouths under water, not quite together
      const V = ['o', 'u', 'i', 'y', 'a', 'm', 'e'], S = []; let t = 0; for (let k = 0; k < 13; k++) { const d = .1 + .16 * MR(), f = 62 + 70 * MR(); S.push([t, d, f, f * rnd(.6, 1.6), pick(V), pick(V), rnd(.7, 1)]); t += d + (k % 4 === 3 ? .1 : .035); }
      voice(S, { size: .62, growl: 38, rattle: .8, sub: .5, jit: 90, wide: 30, drive: 2.4, vol: .6, send: .7 }); voice(S.map(q => [q[0] + .05, q[1], q[2] * 2.9, q[3] * 2.7, q[5], q[4], q[6]]), { size: 1.25, growl: 57, rattle: .9, vib: 11, vibd: 160, vol: .24, send: .9 }); for (let k = 0; k < 16; k++) { const f = rnd(180, 620); tone(f, .09, { t: at(k * .15 + rnd(0, .08)), slide: f * .9, vol: .12, send: .4 }); } rumble(2.4, .4, 130, { attack: .4 });
    },
    drake: () => { voice([[0, .34, 60, 128, 'o', 'a', .8], [.34, .8, 128, 96, 'a', 'e'], [1.14, .6, 96, 42, 'e', 'o', .8]], { size: .56, growl: 24, rattle: .85, sub: .6, breath: 1.3, drive: 4, jit: 80, wide: 26, vol: .8, send: .4 }); rumble(1.7, .8, 210, { attack: .1 }); noise(1.5, { type: 'bandpass', f: 460, slide: 230, q: .8, vol: .34, attack: .15 }); crackle(1.4, .3, 1500, { attack: .3 }); },
    sayDrake: () => { voice([[0, .22, 70, 74, 'u'], [.27, .2, 78, 70, 'a'], [.52, .26, 80, 72, 'e'], [.9, .24, 72, 78, 'o'], [1.2, 1.05, 92, 44, 'u', 'm']], { size: .58, growl: 25, rattle: .7, sub: .6, breath: .7, drive: 3.2, jit: 45, wide: 20, vol: .82, send: .5, hiss: [[.46, .04, 3600, .2], [.76, .06, 4200, .24], [1.17, .04, 1400, .3]] }); rumble(2.3, .7, 170, { attack: .1 }); crackle(2.1, .22, 1400, { attack: .2 }); },
    sayGod: () => { const S = [[0, .2, 104, 100, 'a', 'i'], [.23, .16, 100, 98, 'a'], [.42, .17, 100, 104, 'i'], [.62, .32, 126, 112, 'y'], [1.02, .14, 102, 100, 'o'], [1.18, .28, 112, 100, 'u'], [1.62, .36, 158, 140, 'i'], [2.0, .62, 128, 68, 'e', 'y']]; voice(S, { size: .74, sub: .4, fifth: .16, growl: 21, rattle: .25, drive: 2.6, vol: .8, send: .7, wide: 16, jit: 14, hiss: [[1.5, .12, 1900, .3], [.92, .1, 5200, .16]] }); noise(2.2, { f: 240, slide: 70, vol: .5, attack: .02, send: .3 }); rumble(2.4, .9, 150, { attack: .04 }); crackle(.5, .5, 2400, { t: at(1.6) }); },
    // ---- v62: Jacques (a rapier, an anchor, something from the deep), Jupiter (nothing but lightning), the harbour, the Reaper
    rapier: () => { noise(.11, { type: 'bandpass', f: 2300, slide: 9000, q: 1.9, vol: .3, attack: .018 }); ring([5100, 7300], .2, .016, { t: at(.02) }); },
    rapierBig: () => { noise(.2, { type: 'bandpass', f: 1500, slide: 9200, q: 1.6, vol: .36, attack: .05 }); noise(.1, { t: at(.06), type: 'highpass', f: 6200, vol: .1 }); ring([4300, 6200, 8100], .42, .024, { t: at(.06), send: .1 }); },
    pierce: () => { noise(.03, { type: 'highpass', f: 4200, vol: .44 }); noise(.11, { t: at(.012), type: 'bandpass', f: 1150, slide: 380, q: 1.3, vol: .42 }); tone(210, .09, { type: 'triangle', slide: -120, vol: .24 }); ring([5600], .12, .014); },
    anchorThrow: () => { noise(.36, { type: 'bandpass', f: 240, slide: 1250, q: 1, vol: .5, attack: .1 }); tone(76, .3, { slide: 44, vol: .26, attack: .08 }); for (let k = 0; k < 7; k++) noise(.03, { t: at(.08 + k * .042), type: 'bandpass', f: 1300 + k * 90, q: 2.2, vol: .1 }); },      // air, and the rope running out
    anchorHit: () => { ring([410, 655, 1130, 1720], .5, .075, { type: 'triangle', send: .12 }); noise(.08, { f: 1700, slide: 260, vol: .5 }); tone(92, .24, { slide: -44, vol: .5 }); },
    anchorLand: () => { ring([330, 540, 905, 1480], .7, .06, { type: 'triangle', send: .2 }); noise(.2, { f: 900, slide: 110, vol: .5 }); tone(62, .3, { slide: -26, vol: .5 }); },
    ropePull: () => { for (let k = 0; k < 8; k++) noise(.035, { t: at(k * .045), type: 'bandpass', f: 900 + k * 120, slide: 1500 + k * 120, q: 2.4, vol: .2 }); tone(150, .4, { type: 'sawtooth', slide: 120, vol: .06, lp: 700, attack: .05 }); },
    anchorWake: () => { ring([196, 294, 466, 705], 1.5, .11, { type: 'triangle', send: .5 }); tone(98, 1.1, { type: 'sine', slide: 52, vib: 6, vol: .4, send: .4 }); noise(.9, { type: 'bandpass', f: 500, slide: 1500, q: 2.4, vol: .2, send: .4 }); ring([1180, 1770], .7, .03, { t: at(.22), send: .5 }); },      // his anchor comes to life
    anchorGrab: () => { ring([520, 830, 1370], .3, .05, { type: 'triangle' }); noise(.06, { type: 'bandpass', f: 800, q: 1.2, vol: .36 }); },
    anchorSwing: () => { noise(.52, { type: 'bandpass', f: 170, slide: 1500, q: .9, vol: .62, attack: .2 }); tone(58, .5, { slide: 46, vol: .3, attack: .18 }); ring([610, 980], .5, .02, { t: at(.2), type: 'triangle' }); },
    kraken: () => { voice([[0, .5, 52, 84, 'u', 'o'], [.5, .7, 84, 40, 'o', 'u']], { size: .52, growl: 17, rattle: .9, sub: .6, breath: .9, drive: 3, jit: 80, wide: 26, vol: .62, send: .5 }); for (let k = 0; k < 8; k++) { noise(.12, { t: at(.03 + k * .05), f: 900, slide: 170, q: 5, vol: .26 }); tone(170 + 20 * k, .16, { t: at(.03 + k * .05), slide: -90, vib: 17, vol: .12 }); } noise(.7, { type: 'bandpass', f: 420, slide: 1300, q: 1.6, vol: .3, attack: .05 }); },
    lash: () => { noise(.17, { type: 'bandpass', f: 600, slide: 2400, q: 1.6, vol: .34, attack: .05 }); noise(.09, { t: at(.13), f: 1000, slide: 200, q: 4, vol: .4 }); tone(150, .16, { t: at(.12), slide: -80, vib: 15, vol: .24 }); },
    volt: () => { noise(.17, { type: 'bandpass', f: 330, slide: 1300, q: 1, vol: .3, attack: .04 }); crackle(.2, .9, 3600, { q: .5 }); tone(140, .14, { type: 'square', slide: 130, vib: 55, vol: .07, lp: 2600 }); },
    voltBig: () => { noise(.3, { type: 'bandpass', f: 260, slide: 1500, q: .9, vol: .42, attack: .1 }); crackle(.36, 1.2, 3100, { q: .4 }); tone(96, .3, { type: 'square', slide: 120, vib: 50, vol: .1, lp: 2200 }); },
    voltHit: () => { noise(.07, { f: 1500, slide: 280, vol: .42 }); tone(112, .16, { type: 'triangle', slide: -58, vol: .4 }); crackle(.16, 1, 3800, { q: .5 }); },
    joltcast: () => { crackle(.4, 1.1, 3200, { q: .4 }); noise(.32, { type: 'bandpass', f: 500, slide: 5200, q: 1, vol: .34, attack: .03 }); tone(190, .3, { type: 'sawtooth', slide: 420, vib: 48, vol: .13, lp: 2800 }); },
    joltHit: () => { noise(.06, { type: 'highpass', f: 1700, vol: .42 }); crackle(.36, 1.3, 2900, { q: .4 }); tone(84, .34, { slide: -40, vol: .46 }); noise(.36, { f: 1700, slide: 120, vol: .28 }); },
    joltstrike: () => { noise(.07, { type: 'highpass', f: 1500, vol: .46 }); crackle(.34, 1.2, 3300, { q: .4 }); noise(.7, { f: 2100, slide: 90, vol: .36, attack: .012 }); rumble(.8, .6, 230, { attack: .02 }); tone(70, .5, { slide: -34, vol: .34 }); },
    joltbeam: () => { crackle(.75, 1.4, 3000, { q: .35 }); [147, 221, 294].forEach(f => tone(f, .6, { type: 'sawtooth', vib: 41, vol: .1, lp: 2700, attack: .01 })); noise(.7, { type: 'bandpass', f: 2100, slide: 900, q: .9, vol: .3 }); tone(58, .7, { slide: -22, vol: .5 }); rumble(.8, .6, 240); },
    pistol: () => { noise(.05, { f: 8200, slide: 1500, vol: .5 }); noise(.3, { f: 1500, slide: 130, vol: .42 }); tone(118, .17, { slide: -76, vol: .42 }); noise(.4, { t: at(.06), f: 620, slide: 150, vol: .1, send: .35 }); },
    flintlock: () => { noise(.03, { type: 'bandpass', f: 2500, q: 2.6, vol: .5 }); tone(330, .03, { type: 'square', vol: .12, lp: 1700 }); noise(.05, { t: at(.12), type: 'bandpass', f: 1500, q: 2, vol: .26 }); },
    scythe: () => { noise(.42, { type: 'bandpass', f: 380, slide: 3600, q: 1.1, vol: .46, attack: .12 }); ring([1870, 2790, 4210], .6, .04, { t: at(.13), send: .3 }); tone(92, .36, { slide: -30, vol: .22 }); },
    scytheWhirl: () => { [0, .15, .3].forEach((d, i) => noise(.18, { t: at(d), type: 'bandpass', f: 520 + i * 60, slide: 2300, q: 1.4, vol: .34, attack: .07 })); ring([2480, 3710], .5, .018, { t: at(.08), send: .3 }); },
    reaperCall: () => { voice([[0, .7, 180, 330, 'u', 'i'], [.7, .5, 330, 240, 'i', 'u']], { size: 1, type: 'triangle', breath: 2.4, vib: 5, vibd: 50, vol: .24, send: .9 }); noise(.9, { type: 'bandpass', f: 700, slide: 2600, q: 2.6, vol: .16, attack: .5 }); },
    rasp: () => voice([[0, .45, 88, 104, 'a', 'o', .8], [.45, .6, 104, 60, 'o', 'u']], { size: .82, breath: 2.6, growl: 19, rattle: .7, sub: .3, jit: 50, vol: .4, send: .6 }),
    avast: () => voice([[0, .16, 104, 134, 'a', 'y'], [.18, .5, 134, 78, 'a', 'e']], { size: .88, growl: 27, rattle: .75, breath: .8, drive: 2, jit: 80, vol: .42, send: .2 }),
    shriek: () => { voice([[0, .14, 420, 700, 'i', 'a'], [.14, .3, 700, 360, 'a', 'u']], { size: 1.24, growl: 51, rattle: .75, breath: .9, jit: 90, vol: .26, send: .3 }); noise(.24, { t: at(.05), f: 800, slide: 200, q: 5, vol: .22 }); },
    squelch: () => { noise(.1, { f: 620, slide: 160, q: 5, vol: .42 }); noise(.12, { t: at(.05), type: 'bandpass', f: 380, slide: 900, q: 4, vol: .3 }); tone(150, .14, { slide: -70, vib: 18, vol: .24 }); },
    skitter: () => { for (let k = 0; k < 4; k++) noise(.018, { t: at(k * .036), type: 'bandpass', f: 1700 + k % 2 * 700, q: 3, vol: .4 }); },
    sayFrank: () => { const S = [[0, .5, 74, 70, 'u', 'a'], [.62, .36, 72, 68, 'a', 'm'], [1.12, .5, 78, 70, 'a', 'i'], [1.86, .34, 72, 76, 'a'], [2.2, .8, 80, 54, 'a', 'i']]; voice(S, { size: .7, sub: .5, breath: .9, growl: 17, rattle: .42, drive: 1.6, jit: 20, wide: 14, vol: .7, send: .5, hiss: [[2.9, .2, 2200, .14]] }); },
    sayShin: () => { const S = [[0, .2, 96, 98, 'o'], [.22, .3, 100, 94, 'a', 'e'], [.6, .34, 94, 90, 'u', 'a'], [1.0, .3, 92, 96, 'o', 'u'], [1.46, .18, 100, 98, 'i', 'm'], [1.66, .3, 104, 96, 'e', 'i'], [2.0, .62, 92, 50, 'u']]; voice(S, { size: .76, sub: .4, breath: 1.7, growl: 14, rattle: .5, jit: 12, wide: 18, vol: .7, send: .85, hiss: [[1.38, .1, 3600, .2]] }); voice(S.map(q => [q[0] + .04, q[1], q[2] * 2, q[3] * 2, q[4], q[5]]), { size: 1.05, breath: 3, type: 'sine', body: 0, vol: .18, send: .9 }); },
    caw: () => { voice([[0, .2, 430, 330, 'a', 'a'], [.3, .24, 450, 290, 'a', 'o']], { size: 1.3, growl: 74, rattle: .95, breath: 1.4, drive: 3.4, jit: 70, vol: .3, send: .35 }); for (const d of [0, .3]) noise(.16, { t: at(d + .01), type: 'bandpass', f: 1900, slide: 1300, q: 1.6, vol: .16 }); },
    sayJack: () => { const S = [[0, .16, 150, 158, 'i'], [.2, .3, 160, 128, 'a', 'i'], [.62, .16, 132, 138, 'o'], [.84, .12, 134, 126, 'y'], [1.02, .46, 172, 138, 'a'], [1.56, .62, 132, 78, 'e', 'i']]; voice(S, { size: .9, sub: .3, breath: 1.3, growl: 27, rattle: .62, drive: 2, jit: 46, wide: 16, vol: .6, send: .6, hiss: [[.16, .06, 5200, .16], [2.12, .16, 5200, .2]] }); voice([2.42, 2.54, 2.66, 2.79].map((d, i) => [d, .085, 210 - i * 20, 172 - i * 16, i % 2 ? 'e' : 'a', 'a']), { size: 1, growl: 41, rattle: .6, breath: 1, drive: 2, vol: .34, send: .5 }); },
    sayReaper: () => { const S = [[0, .4, 92, 88, 'a', 'i'], [.46, .26, 88, 84, 'o'], [.86, .16, 86, 84, 'y'], [1.08, .5, 104, 90, 'a'], [1.64, .8, 88, 50, 'e', 'i']]; voice(S, { size: .76, sub: .4, breath: 1.6, growl: 15, rattle: .5, jit: 12, wide: 18, vol: .7, send: .85, hiss: [[1.34, .08, 2400, .2], [2.3, .4, 5200, .22]] }); voice(S.map(q => [q[0] + .04, q[1], q[2] * 2, q[3] * 2, q[4], q[5]]), { size: 1.05, breath: 3, type: 'sine', body: 0, vol: .18, send: .9 }); tone(110, 2.6, { type: 'sine', vol: .1, attack: .4, send: .8 }); },
    // ---- v65: Jasper (glass, a clipboard and things that should not be mixed), Jackson (a hoe, a rope and a horse)
    clip: () => { noise(.12, { type: 'bandpass', f: 620, slide: 2100, q: 1.1, vol: .3, attack: .03 }); noise(.05, { t: at(.05), type: 'highpass', f: 3800, vol: .08 }); },
    smack: () => { noise(.025, { type: 'highpass', f: 2600, vol: .5 }); noise(.09, { f: 1900, slide: 420, vol: .44 }); tone(230, .07, { type: 'triangle', slide: -130, vol: .22 }); },
    clink: () => { ring([2650, 3980, 5420], .26, .05, { type: 'sine' }); noise(.025, { type: 'highpass', f: 5200, vol: .2 }); },
    shatter: () => { noise(.05, { type: 'highpass', f: 3800, vol: .5 }); [0, .03, .07, .12, .18].forEach((d, i) => ring([3100 + 620 * ((i * 3) % 5), 5200 + 340 * i], .16, .036, { t: at(d), type: 'sine' })); noise(.22, { t: at(.02), type: 'highpass', f: 6200, vol: .16 }); },
    clank: () => { ring([720, 1130, 1890, 2740], .34, .07, { type: 'triangle' }); noise(.05, { f: 2400, slide: 500, vol: .4 }); tone(150, .1, { slide: -60, vol: .26 }); },
    labThrow: () => { noise(.17, { type: 'bandpass', f: 480, slide: 1900, q: 1.1, vol: .34, attack: .04 }); },
    labHit: () => { noise(.03, { type: 'highpass', f: 3200, vol: .4 }); noise(.1, { f: 1500, slide: 300, vol: .38 }); tone(190, .09, { type: 'triangle', slide: -90, vol: .26 }); },
    fuse: () => { crackle(.36, .7, 4200, { q: .5, attack: .02 }); noise(.36, { type: 'bandpass', f: 1800, slide: 5200, q: 1.4, vol: .16, attack: .06 }); for (let k = 0; k < 6; k++) tone(300 + 90 * k, .05, { t: at(.03 + k * .05), slide: 120, vol: .08 }); },
    cough: () => SFX.gas(),
    gas: () => { noise(.7, { type: 'bandpass', f: 2600, slide: 900, q: .8, vol: .24, attack: .03 }); for (let k = 0; k < 7; k++) tone(180 + 50 * ((k * 5) % 7), .08, { t: at(.04 + k * .07), slide: 150, vol: .1 }); },
    iceburst: () => { noise(.08, { type: 'highpass', f: 4600, vol: .4 }); ring([1960, 2620, 3520, 4700], .7, .05, { type: 'sine', send: .3 }); noise(.5, { type: 'bandpass', f: 5200, slide: 1500, q: 1, vol: .18, attack: .01 }); },
    giggle: () => voice([0, .13, .26, .4, .56, .7].map((d, i) => [d, .09, 250 + 26 * (i % 2) + 14 * i, 210 + 12 * i, i % 2 ? 'i' : 'e', 'i']), { size: 1.12, breath: .9, growl: 36, rattle: .3, vol: .42, send: .25 }),
    hoe: () => { noise(.15, { type: 'bandpass', f: 420, slide: 1900, q: 1.1, vol: .42, attack: .045 }); ring([2100, 3300], .16, .014, { t: at(.05) }); },
    hoeBig: () => { noise(.26, { type: 'bandpass', f: 280, slide: 1700, q: 1, vol: .52, attack: .1 }); ring([1800, 2900], .3, .02, { t: at(.09) }); tone(80, .22, { slide: 30, vol: .16, attack: .07 }); },
    till: () => { noise(.03, { type: 'bandpass', f: 2600, q: 1.4, vol: .5 }); noise(.12, { f: 1100, slide: 220, vol: .5 }); tone(160, .11, { type: 'triangle', slide: -84, vol: .36 }); ring([1650, 2480], .12, .03, { type: 'triangle' }); },
    snap: () => { noise(.1, { type: 'bandpass', f: 900, slide: 5200, q: 1.6, vol: .26, attack: .05 }); noise(.035, { t: at(.075), type: 'highpass', f: 2400, vol: .6 }); noise(.12, { t: at(.08), type: 'bandpass', f: 1900, slide: 700, q: .9, vol: .2, send: .2 }); },
    snapBig: () => { noise(.15, { type: 'bandpass', f: 520, slide: 5200, q: 1.4, vol: .34, attack: .09 }); noise(.045, { t: at(.12), type: 'highpass', f: 1800, vol: .8 }); tone(210, .07, { t: at(.12), type: 'triangle', slide: -120, vol: .24 }); noise(.22, { t: at(.13), type: 'bandpass', f: 1700, slide: 500, q: .8, vol: .24, send: .35 }); },
    lashHit: () => { noise(.03, { type: 'highpass', f: 2200, vol: .54 }); noise(.08, { t: at(.01), type: 'bandpass', f: 1500, slide: 500, q: 1.2, vol: .4 }); tone(240, .06, { type: 'triangle', slide: -130, vol: .2 }); },
    ropeWhirl: () => { [0, .13, .26].forEach((d, i) => noise(.15, { t: at(d), type: 'bandpass', f: 380 + 60 * i, slide: 1250, q: 1.3, vol: .32, attack: .06 })); },
    whistle: () => { for (const [d, f, s, l] of [[0, 1500, 900, .16], [.2, 2500, -1100, .3]]) { tone(f, l, { t: at(d), slide: s, vol: .2, attack: .02, vib: 9, send: .4 }); tone(f * 2, l, { t: at(d), slide: s * 2, vol: .03, attack: .02 }); noise(l, { t: at(d), type: 'bandpass', f, slide: f + s, q: 7, vol: .2, attack: .02 }); } },
    neigh: () => { voice([[0, .12, 520, 900, 'i', 'i', .8], [.12, .16, 900, 780, 'i', 'e'], [.28, .16, 790, 640, 'e', 'i'], [.44, .18, 650, 480, 'e', 'a'], [.62, .34, 480, 250, 'a', 'u']], { size: 1.05, growl: 23, rattle: .85, breath: 1.1, jit: 60, vib: 13, vibd: 90, vol: .46, send: .35 }); noise(.3, { t: at(.95), type: 'bandpass', f: 700, slide: 300, q: 1.2, vol: .22, attack: .04 }); },
    hoof: () => { tone(120, .07, { slide: -50, vol: .4 }); noise(.04, { type: 'bandpass', f: 900, q: 1.6, vol: .36 }); tone(100, .07, { t: at(.075), slide: -40, vol: .3 }); noise(.035, { t: at(.075), type: 'bandpass', f: 760, q: 1.6, vol: .28 }); },
    poof: () => { noise(.34, { type: 'bandpass', f: 1300, slide: 260, q: .7, vol: .42, attack: .015 }); noise(.5, { f: 520, slide: 120, vol: .3, attack: .03 }); tone(130, .16, { slide: -60, vol: .2 }); },
    // ---- the fighters shout when they let go of an ultimate
    cryJacques: () => voice([[0, .3, 96, 118, 'a', 'y'], [.3, .22, 118, 92, 'o'], [.56, .7, 128, 58, 'a', 'o']], { size: .84, growl: 24, rattle: .55, sub: .35, breath: .6, drive: 2.4, jit: 40, vol: .58, send: .35 }), cryJupiter: () => { voice([[0, .2, 116, 140, 'a', 'i'], [.22, .85, 148, 84, 'o', 'a']], { size: .8, sub: .35, fifth: .15, growl: 20, rattle: .2, drive: 2.2, breath: .2, vol: .62, send: .7, wide: 14 }); rumble(1.1, .5, 170, { attack: .05 }); },
    cryJasper: () => voice([[0, .08, 230, 300, 'e', 'u', .8], [.1, .24, 300, 380, 'u', 'i'], [.38, .5, 390, 210, 'a', 'a']], { size: 1.1, breath: .7, growl: 33, rattle: .35, drive: 1.8, jit: 30, vol: .48, send: .3, hiss: [[0, .04, 3800, .2]] }), cryJackson: () => voice([[0, .1, 170, 210, 'i', 'i', .8], [.1, .5, 220, 260, 'i', 'a'], [.62, .45, 250, 140, 'a', 'a']], { size: .98, breath: .4, growl: 21, rattle: .25, drive: 2, jit: 26, vol: .5, send: .4 }),
    cryJohn: () => voice([[0, .12, 150, 196, 'y', 'a', .8], [.12, .55, 200, 150, 'a']], { drive: 1.8, breath: .3, vol: .5, send: .3 }), cryJane: () => voice([[0, .045, 300, 470, 'e', 'a', .9], [.045, .2, 500, 455, 'a', 'a', 1], [.245, .07, 440, 300, 'a', 'y', .7]], { size: 1.24, breath: .75, drive: 3.4, jit: 34, growl: 58, rattle: .22, wide: 14, vol: .5, send: .18, hiss: [[0, .05, 2300, .32]] }), cryJones: () => voice([[0, .22, 118, 124, 'e', 'o'], [.26, .2, 132, 128, 'a'], [.5, .6, 150, 104, 'u', 'o']], { size: .95, breath: .5, vib: 6, vibd: 40, fifth: .2, vol: .46, send: .7 }),
    cryJaggy: () => voice([[0, .2, 92, 170, 'o', 'a'], [.2, .75, 176, 88, 'a', 'o']], { size: .76, growl: 29, rattle: .8, sub: .4, breath: .8, drive: 3, jit: 60, vol: .6, send: .25 }), cryJerome: () => { voice([[0, .55, 131, 131, 'a'], [.6, .9, 131, 98, 'e', 'm']], { fifth: .3, vib: 5, vibd: 24, breath: .15, vol: .46, send: .85 }); }, cryJuno: () => voice([[0, .07, 330, 420, 'i', 'a', .9], [.09, .2, 430, 300, 'a', 'y']], { size: 1.22, breath: 1.1, vol: .4, send: .3 }),
    cryJragon: () => voice([[0, .22, 70, 128, 'o', 'a'], [.22, .7, 128, 60, 'a', 'o']], { size: .64, growl: 26, rattle: .8, sub: .5, breath: .9, drive: 3.4, jit: 60, vol: .66, send: .3 }), cryJracula: () => { voice([0, .17, .33, .48, .62].map((d, i) => [d, .12, 178 - i * 13, 150 - i * 12, 'a', 'y']), { size: .95, breath: .5, drive: 1.6, vol: .5, send: .6 }); noise(.5, { type: 'bandpass', f: 5200, slide: 3200, q: 1.2, vol: .12, attack: .2 }); },
    // ---- the noises the monsters make: when they come at you, and when they go down
    groan: () => voice([[0, .3, 78, 96, 'm', 'o', .8], [.3, .6, 96, 62, 'o', 'y']], { size: .92, growl: 23, rattle: .6, breath: .8, jit: 90, vol: .4, send: .2 }), moan: () => voice([[0, .5, 104, 122, 'u', 'o'], [.5, .6, 122, 84, 'o', 'u']], { size: .9, breath: 1.8, vib: 4, vibd: 50, vol: .36, send: .5 }), rattle: () => { for (let k = 0; k < 8; k++) { noise(.024, { t: at(k * .05 + rnd(0, .02)), type: 'bandpass', f: rnd(1200, 2900), q: 3, vol: .5 }); tone(rnd(300, 640), .03, { t: at(k * .05), type: 'triangle', slide: -120, vol: .12 }); } },
    snarl: () => voice([[0, .16, 120, 170, 'e', 'a'], [.16, .4, 170, 92, 'a', 'o']], { size: .84, growl: 36, rattle: .85, breath: 1.1, drive: 2.6, jit: 60, vol: .4 }), hiss: () => { noise(.62, { type: 'bandpass', f: 4300, slide: 2600, q: 1.3, vol: .3, attack: .06, send: .2 }); voice([[0, .5, 210, 130, 'i', 'a', .7]], { breath: 3, vol: .16, send: .3 }); }, cackle: () => voice([0, .11, .21, .32, .42].map((d, i) => [d, .075, 330 - i * 22, 270 - i * 16, i % 2 ? 'e' : 'i', 'a']), { size: 1.2, growl: 47, rattle: .5, drive: 2, vol: .34, send: .3 }),
    wail: () => voice([[0, .5, 340, 520, 'u', 'o'], [.5, .7, 520, 280, 'o', 'u']], { size: 1.1, type: 'triangle', breath: .9, vib: 6, vibd: 60, vol: .36, send: .9 }), gurgle: () => { voice([[0, .2, 90, 70, 'o', 'u'], [.22, .2, 84, 110, 'u', 'a'], [.44, .3, 100, 54, 'a', 'm']], { size: .78, growl: 17, rattle: .95, sub: .4, jit: 90, vol: .44, send: .2 }); for (let k = 0; k < 5; k++) tone(rnd(160, 380), .07, { t: at(k * .11), slide: 200, vol: .09 }); }, choke: () => voice([[0, .1, 190, 230, 'y', 'a'], [.1, .34, 226, 88, 'a', 'o']], { size: .95, growl: 33, rattle: .5, breath: .6, drive: 1.6, vol: .4 }),
    // Jaggy on all fours, throat to the sky: up in a long slide, held, and down again, with the hills answering
    wolfhowl: () => { voice([[0, .34, 235, 520, 'u', 'o', .8], [.34, .62, 560, 588, 'o', 'u', 1], [.96, .5, 580, 330, 'u', 'u', .7]], { size: .98, type: 'triangle', breath: .34, vib: 5.4, vibd: 22, jit: 24, drive: 1.5, body: .8, vol: .62, send: .85 }); tone(235, .34, { slide: 285, vol: .1, attack: .1, send: .5 }); tone(560, .7, { t: at(.34), slide: 28, vol: .15, vib: 5.4, attack: .05, send: .7 }); tone(588, .5, { t: at(.98), slide: -250, vol: .1, attack: .04, send: .7 }); },
    ricochet: () => { ring([3400, 5120, 6900], .16, .05); noise(.03, { type: 'highpass', f: 3800, vol: .34 }); tone(2650, .34, { t: at(.012), slide: -1500, vol: .16, vib: 34, attack: .006, send: .35 }); tone(3980, .2, { t: at(.012), slide: -2100, vol: .05, attack: .006, send: .3 }); },
    howl: () => { tone(300, 1.3, { type: 'sawtooth', slide: 330, vol: .22, lp: 1600, attack: .35, vib: 6 }); tone(450, 1.3, { slide: 220, vol: .15, attack: .4, vib: 6 }); },
    roar: () => { [58, 87].forEach(f => tone(f, 1.3, { type: 'sawtooth', slide: -f * .3, vib: 21, vol: .26, lp: 620, attack: .1 })); noise(1.2, { type: 'bandpass', f: 520, slide: 240, q: 1, vol: .34, attack: .1 }); rumble(1.2, .6, 240, { attack: .08 }); },
    raise: () => { [110, 164.8, 220, 311].forEach((f, i) => tone(f, 1, { t: at(i * .06), type: i ? 'sine' : 'sawtooth', slide: f * .5, vib: 6, vol: .17 - i * .03, lp: 900, attack: .22, send: .5 })); noise(.8, { type: 'bandpass', f: 380, slide: 1900, q: 2.4, vol: .2, attack: .3 }); [0, .07, .12].forEach(d => noise(.06, { t: at(d), type: 'bandpass', f: 2600, slide: 1200, q: .8, vol: .16 })); },      // pages turning, then a low choir coming up out of the floor
    // Versus: the bell that starts a round, the last seconds of the clock, and the end of a round
    gong: () => { [1, 2.02, 2.74, 3.76, 5.1].forEach((m, i) => tone(196 * m, 2.2 - i * .34, { type: 'sine', vol: .26 / (1 + i * .55), slide: -1.5 * m, send: .5 })); noise(.05, { type: 'bandpass', f: 2300, q: .8, vol: .3 }); tone(92, .3, { slide: -30, vol: .3 }); },
    tick: () => { tone(1180, .045, { type: 'square', vol: .1, lp: 3000 }); noise(.02, { type: 'bandpass', f: 3400, q: 2, vol: .2 }); },
    ko: () => { rumble(1.1, .7, 190, { attack: .004 }); tone(120, .8, { type: 'sawtooth', slide: -78, vol: .3, lp: 700 }); noise(.28, { type: 'bandpass', f: 900, slide: -600, q: .7, vol: .4 }); [98, 147].forEach(f => tone(f, 1.4, { t: at(.05), type: 'sine', vol: .16, slide: -6, send: .7 })); },
    holy: () => { ring([1046, 1568, 2093, 3136], .8, .07, { send: .35 }); noise(.34, { type: 'bandpass', f: 1200, slide: 6400, q: .8, vol: .26, attack: .03 }); tone(196, .3, { slide: -70, vol: .24 }); },
    spirit: () => { noise(.3, { type: 'bandpass', f: 500, slide: 2600, q: 1.8, vol: .26, attack: .07 }); [523, 784].forEach((f, i) => tone(f, .42, { slide: f * .5, vib: 9, vol: .12 - i * .04, attack: .06, send: .4 })); },
    special: () => { [0, 4, 7, 12].forEach((s, i) => tone(mtof(57 + s), .6, { t: at(i * .07), type: 'sawtooth', vol: .12, lp: 2000, slide: 20 })); noise(.5, { type: 'bandpass', f: 300, slide: 3000, vol: .14 }); },
    // ---- movement and bodies
    jump: () => tone(260, .16, { type: 'square', slide: 220, vol: .1, lp: 1500 }),
    grabReach: () => { noise(.16, { type: 'bandpass', f: 700, slide: 1500, q: .8, vol: .3 }); },
    grabHold: () => { noise(.07, { type: 'lowpass', f: 900, vol: .7 }); tone(130, .12, { type: 'triangle', slide: -60, vol: .5 }); noise(.12, { type: 'bandpass', f: 2600, slide: -900, q: 1.4, vol: .22, t: at(.03) }); },
    throwBody: () => { noise(.34, { type: 'bandpass', f: 300, slide: 1700, q: .7, vol: .5 }); tone(105, .2, { type: 'triangle', slide: -40, vol: .35 }); },
    leap: () => noise(.25, { type: 'bandpass', f: 400, slide: 1600, vol: .24 }),
    pounce: () => { noise(.28, { type: 'bandpass', f: 380, slide: 1700, vol: .28 }); tone(112, .34, { type: 'sawtooth', slide: 46, vib: 27, vol: .2, lp: 760, attack: .04 }); },
    swoop: () => noise(.42, { type: 'bandpass', f: 2300, slide: 520, q: 1.6, vol: .24, attack: .1 }),
    suck: () => { noise(.3, { type: 'bandpass', f: 900, slide: 400, q: 3, vol: .24 }); tone(80, .3, { slide: 30, vol: .22 }); },
    bat: () => { tone(2400, .12, { slide: 900, vol: .1 }); tone(2000, .12, { t: at(.1), slide: 1100, vol: .1 }); },
    hurt: () => { tone(200, .25, { type: 'sawtooth', slide: -120, vol: .3, lp: 900 }); noise(.15, { f: 900, vol: .2 }); },
    fall: () => { noise(.3, { f: 500, slide: 80, vol: .4 }); tone(70, .3, { slide: -30, vol: .4 }); },
    die: () => { tone(160, .4, { type: 'sawtooth', slide: -110, vol: .22, lp: 700 }); noise(.25, { f: 700, slide: 120, vol: .25 }); },
    bossdie: () => { for (let i = 0; i < 5; i++) { const t = at(i * .12); tone(120 - i * 14, .5, { t, type: 'sawtooth', slide: -60, vol: .25, lp: 600 }); noise(.4, { t, f: 900, slide: 80, vol: .3 }); } },
    // ---- the Sinister Sector (stand-ins: js/audio.js plays the recordings of these names if there are any)
    greyCall: () => { voice([[0, .14, 420, 610, 'i', 'e', .8], [.16, .42, 560, 250, 'e', 'u']], { size: 1.25, breath: 1.3, growl: 31, rattle: .6, vib: 11, vibd: 60, jit: 40, vol: .34, send: .4 }); tone(1240, .4, { type: 'sine', slide: -620, vib: 17, vol: .05, send: .5 }); },
    greyClaw: () => { noise(.16, { type: 'bandpass', f: 1500, slide: 3600, q: 1.2, vol: .3, attack: .03 }); noise(.05, { t: at(.09), type: 'highpass', f: 3600, vol: .3 }); tone(380, .1, { type: 'triangle', slide: 220, vol: .08 }); },
    crawlCall: () => { noise(.34, { type: 'bandpass', f: 3900, slide: -1600, q: 2, vol: .24, attack: .02 }); for (let k = 0; k < 7; k++) noise(.014, { t: at(k * .034), type: 'bandpass', f: 2400 + k % 2 * 900, q: 5, vol: .42 }); voice([[0, .3, 520, 300, 'i', 'a', .7]], { size: 1.4, breath: 2, growl: 44, rattle: .8, vol: .16 }); },
    crawlClimb: () => { for (let k = 0; k < 5; k++) noise(.014, { t: at(k * .03), type: 'bandpass', f: 1500 + k % 2 * 800, q: 3.5, vol: .42 }); },
    crawlDrop: () => { noise(.34, { type: 'bandpass', f: 900, slide: 2400, q: 1.1, vol: .24, attack: .05 }); voice([[0, .32, 480, 900, 'e', 'i', .8]], { size: 1.4, breath: 1.8, growl: 38, rattle: .7, vol: .24, send: .2 }); },
    crawlLand: () => { tone(130, .08, { slide: -60, vol: .3 }); noise(.06, { type: 'bandpass', f: 900, q: 1.2, vol: .4 }); for (let k = 0; k < 3; k++) noise(.014, { t: at(.03 + k * .03), type: 'bandpass', f: 2100, q: 4, vol: .34 }); },
    crawlBite: () => { noise(.05, { type: 'bandpass', f: 2600, q: 1.6, vol: .5 }); noise(.05, { t: at(.055), type: 'bandpass', f: 1500, q: 1.4, vol: .5 }); tone(240, .07, { t: at(.05), type: 'square', slide: -120, vol: .08, lp: 1400 }); },
    soldierCall: () => { voice([[0, .3, 82, 104, 'o', 'a', .8], [.3, .5, 100, 58, 'a', 'u']], { size: .88, growl: 21, rattle: .8, breath: 1.1, sub: .3, jit: 90, vol: .42, send: .2 }); noise(.4, { t: at(.2), type: 'bandpass', f: 700, slide: -300, q: 3, vol: .16 }); },
    limbWind: () => { noise(.5, { type: 'bandpass', f: 380, slide: 420, q: 2.4, vol: .3, attack: .2 }); tone(70, .5, { type: 'sawtooth', slide: 50, vib: 14, vol: .16, lp: 500, attack: .15 }); for (const d of [.08, .2, .31]) noise(.05, { t: at(d), type: 'bandpass', f: 1100, slide: -500, q: 2, vol: .28 }); },
    limbStretch: () => { noise(.26, { type: 'bandpass', f: 420, slide: 1900, q: 1.1, vol: .5, attack: .02 }); tone(120, .26, { type: 'sawtooth', slide: 150, vib: 26, vol: .2, lp: 900 }); noise(.06, { t: at(.16), type: 'highpass', f: 1900, vol: .4 }); noise(.3, { t: at(.34), type: 'bandpass', f: 900, slide: -560, q: 2, vol: .2 }); },
    limbHit: () => { tone(110, .16, { slide: -50, vol: .44 }); noise(.12, { type: 'bandpass', f: 700, slide: -400, q: .9, vol: .5 }); noise(.06, { t: at(.03), type: 'bandpass', f: 1700, q: 1.4, vol: .3 }); },
    wormDig: () => { rumble(.42, .34, 210, { attack: .05 }); noise(.26, { type: 'bandpass', f: 520, slide: -220, q: 1, vol: .2, attack: .05 }); for (const d of [.05, .14, .25]) noise(.03, { t: at(d), type: 'bandpass', f: 1500, q: 2, vol: .16 }); },
    wormRumble: () => { rumble(.72, .62, 170, { attack: .3 }); tone(44, .7, { type: 'sine', slide: 26, vib: 13, vol: .36, attack: .3 }); },
    wormRise: () => { rumble(.6, .7, 320, { attack: .004 }); noise(.3, { type: 'bandpass', f: 700, slide: 900, q: .8, vol: .46 }); voice([[.06, .6, 70, 150, 'o', 'a']], { size: .6, growl: 24, rattle: .8, sub: .5, breath: 1.2, drive: 2.4, vol: .46, send: .25 }); },
    wormCall: () => voice([[0, .22, 96, 150, 'o', 'a'], [.22, .5, 150, 66, 'a', 'u']], { size: .58, growl: 27, rattle: .8, sub: .5, breath: 1.3, drive: 2.6, jit: 50, vol: .48, send: .3 }),
    wormBite: () => { noise(.1, { type: 'bandpass', f: 420, slide: 1100, q: .9, vol: .5 }); noise(.07, { t: at(.08), type: 'bandpass', f: 1900, slide: -900, q: 1.1, vol: .66 }); tone(90, .24, { t: at(.08), slide: -44, vol: .5 }); noise(.2, { t: at(.12), f: 700, slide: -400, vol: .32 }); },
    wormSink: () => { rumble(.6, .5, 260, { attack: .02 }); noise(.5, { type: 'bandpass', f: 900, slide: -680, q: 1, vol: .3, attack: .04 }); tone(120, .5, { slide: -80, vol: .24 }); },
    commanderCall: () => { voice([[0, .22, 88, 126, 'a', 'e'], [.24, .7, 130, 54, 'a', 'o']], { size: .74, fifth: .3, growl: 29, rattle: .7, sub: .45, breath: .8, drive: 2.6, jit: 30, vol: .5, send: .5 }); tone(660, .6, { type: 'square', slide: -420, vib: 31, vol: .05, lp: 2400, send: .4 }); },
    rifleCharge: () => { tone(180, .62, { type: 'sawtooth', slide: 900, vol: .13, lp: 2600, attack: .2 }); tone(360, .62, { type: 'sine', slide: 1700, vib: 24, vol: .12, attack: .25 }); noise(.05, { type: 'bandpass', f: 1500, q: 3, vol: .3 }); },
    rifleShot: () => { tone(1700, .2, { type: 'square', slide: -1440, vol: .16, lp: 4200 }); tone(820, .24, { type: 'sawtooth', slide: -680, vol: .18, lp: 2600 }); tone(120, .14, { slide: -60, vol: .34 }); noise(.07, { type: 'highpass', f: 2600, vol: .3 }); },
    rifleButt: () => { noise(.16, { type: 'bandpass', f: 480, slide: 1300, q: 1, vol: .38, attack: .04 }); tone(150, .1, { t: at(.07), slide: -70, vol: .36 }); ring([720, 1130, 1840], .16, .05); },
    commanderBreak: () => { noise(.05, { type: 'bandpass', f: 1900, q: 1.6, vol: .5 }); tone(96, .3, { t: at(.35), slide: -40, vol: .4 }); ring([520, 890, 1410], .3, .06); rumble(1.4, .5, 300, { attack: .5 }); tone(60, 1.5, { type: 'sawtooth', slide: 150, vib: 19, vol: .2, lp: 900, attack: .5 }); for (const d of [.7, .8, .92, 1.1]) noise(.04, { t: at(d), type: 'highpass', f: 2600, vol: .44 }); },
    commanderClaw: () => { noise(.17, { type: 'bandpass', f: 900, slide: 3200, q: 1, vol: .46, attack: .03 }); noise(.05, { t: at(.08), type: 'highpass', f: 3000, vol: .36 }); tone(170, .14, { type: 'sawtooth', slide: -80, vol: .16, lp: 1100 }); },
    tendrilWind: () => { noise(.9, { type: 'bandpass', f: 300, slide: 700, q: 2, vol: .36, attack: .4 }); tone(62, .9, { type: 'sawtooth', slide: 76, vib: 17, vol: .22, lp: 620, attack: .35 }); for (const d of [.12, .28, .43, .56, .68, .78]) noise(.04, { t: at(d), type: 'bandpass', f: 1300, slide: -500, q: 2.4, vol: .26 }); },
    tendrilLash: () => { [0, .05, .1].forEach((d, i) => noise(.17, { t: at(d), type: 'bandpass', f: 520 + 160 * i, slide: 1900, q: 1.1, vol: .36, attack: .03 })); noise(.06, { t: at(.14), type: 'highpass', f: 2100, vol: .5 }); tone(110, .16, { t: at(.12), slide: -50, vol: .36 }); },
    tendrilStretch: () => { noise(.34, { type: 'bandpass', f: 360, slide: 2300, q: .9, vol: .6, attack: .02 }); tone(90, .34, { type: 'sawtooth', slide: 190, vib: 30, vol: .28, lp: 1000 }); noise(.08, { t: at(.17), type: 'highpass', f: 1700, vol: .6 }); rumble(.4, .5, 300, { attack: .02 }); noise(.34, { t: at(.42), type: 'bandpass', f: 1100, slide: -760, q: 1.6, vol: .26 }); },
    cubeCharge: () => { tone(220, 1, { type: 'triangle', slide: 1100, vib: 9, vol: .17, attack: .15, send: .2 }); tone(331, 1, { type: 'square', slide: 1660, vib: 13, vol: .05, lp: 3000, attack: .3 }); [0, .25, .45, .6, .72, .81, .88, .94].forEach((d, i) => tone(900 + 90 * i, .035, { t: at(d), type: 'square', vol: .09, lp: 3600 })); },
    cubePulse: () => { tone(900, .5, { type: 'sawtooth', slide: -840, vol: .2, lp: 3200 }); tone(70, .5, { slide: -34, vol: .5 }); crackle(.5, 1.3, 3400, { q: .5 }); noise(.5, { type: 'bandpass', f: 3600, slide: -3000, q: .8, vol: .36, send: .3 }); },
    teleport: () => { tone(110, 2.4, { type: 'sawtooth', slide: 330, vib: 7, vol: .14, lp: 1300, attack: .6, send: .4 }); tone(440, 2.4, { type: 'sine', slide: 880, vib: 12, vol: .1, attack: 1, send: .5 }); noise(2.3, { type: 'bandpass', f: 500, slide: 3200, q: 2.2, vol: .22, attack: 1 }); for (let k = 0; k < 14; k++) tone(700 + (k * 373) % 1300, .07, { t: at(.5 + k * .13), type: 'sine', vol: .07, send: .5 }); },
    teleportIn: () => { tone(1500, .4, { type: 'square', slide: -1420, vol: .12, lp: 3600 }); tone(76, .5, { slide: -40, vol: .5 }); noise(.4, { type: 'bandpass', f: 2600, slide: -2200, q: .8, vol: .44 }); ring([740, 1110, 1865, 2790], .8, .05, { send: .4 }); },
    sayCommander: () => {      // clipped, deep, with a second voice a fifth above, and a click between the words
      const L = [[0, 'a', 'i'], [.2, 'o', 'e'], [.34, 'i', 'u'], [.62, 'e', 'a'], [.78, 'u', 'o'], [1.1, 'a', 'u'], [1.24, 'i', 'a'], [1.46, 'o', 'i'], [1.8, 'e', 'o'], [1.98, 'a', 'e'], [2.24, 'u', 'a'], [2.6, 'a', 'o']];
      voice(L.map(([d, a, b], i) => [d, i === 11 ? .5 : .12 + (i % 3) * .03, 104 + (i * 37) % 46, 84 + (i * 53) % 40, a, b]), { size: .78, fifth: .4, growl: 31, rattle: .5, sub: .35, breath: .4, drive: 2.4, jit: 14, vol: .5, send: .45 }); L.forEach(([d], i) => { if (i % 2) noise(.02, { t: at(d - .02), type: 'bandpass', f: 2300 + 300 * (i % 3), q: 4, vol: .34 }); tone(520 + (i * 211) % 700, .05, { t: at(d), type: 'square', vol: .03, lp: 2600, send: .4 }); });
    },
    // ---- the game itself
    ready: () => { tone(880, .12, { type: 'triangle', vol: .18 }); tone(1320, .2, { t: at(.1), type: 'triangle', vol: .18 }); },
    reward: () => [0, 4, 7, 12].forEach((s, i) => tone(mtof(64 + s), .35, { t: at(i * .09), type: 'triangle', vol: .2, send: .2 })),
    pick: () => { tone(520, .1, { type: 'square', vol: .12, lp: 2500 }); tone(780, .15, { t: at(.08), type: 'square', vol: .12, lp: 2500 }); },
    heal: () => { tone(660, .2, { vol: .12 }); tone(990, .3, { t: at(.1), vol: .1 }); },
    pickup: () => { tone(740, .08, { type: 'triangle', vol: .16 }); tone(1110, .14, { t: at(.06), type: 'triangle', vol: .16 }); },
    click: () => { tone(620, .045, { type: 'triangle', vol: .10, lp: 1800 }); tone(310, .06, { type: 'sine', vol: .10 }); noise(.012, { type: 'bandpass', f: 2200, vol: .04 }); },      // a menu button
    empty: () => { tone(180, .05, { type: 'square', vol: .12, lp: 900 }); noise(.03, { type: 'highpass', f: 4000, vol: .08 }); },
    stage: () => { tone(55, 2, { type: 'sawtooth', vol: .25, lp: 300, attack: .5, send: .3 }); tone(58, 2, { type: 'sawtooth', vol: .2, lp: 300, attack: .5 }); noise(1.5, { f: 300, vol: .2, attack: .6 }); },
    wave: () => { tone(98, .5, { type: 'sawtooth', slide: 30, vol: .25, lp: 500 }); noise(.4, { f: 400, vol: .2 }); },
    boss: () => { for (let i = 0; i < 3; i++) tone(65 - i * 5, 1.4, { t: at(i * .35), type: 'sawtooth', slide: -10, vol: .25, lp: 400, attack: .1 }); noise(1.2, { f: 250, vol: .3, attack: .3 }); },
    over: () => [0, -3, -7, -12].forEach((s, i) => tone(mtof(60 + s), .9, { t: at(i * .35), type: 'triangle', vol: .22, send: .3 })),
    win: () => [0, 4, 7, 12, 16, 19, 24].forEach((s, i) => tone(mtof(60 + s), .5, { t: at(i * .12), type: 'triangle', vol: .2, send: .25 })),
    step: () => { noise(.064, { f: 1250, slide: 270, vol: .4 }); tone(149, .105, { slide: -71, vol: .32 }); },
    breath: () => { noise(.55, { type: 'bandpass', f: 860, slide: 285, q: 1.7, attack: .07, vol: .45 }); noise(.37, { f: 2300, slide: 900, attack: .11, vol: .13 }); }
  };
  // Each reviewed sample has an existing live fallback if the bank is unavailable.
  const alternatives = {
    "skillCut": "cut",
    "rootChop": "chop",
    "hookPierce": "pierce",
    "clawHit": "rake",
    "ripHit": "maul",
    "bladeAir": "slash",
    "bladeWide": "slashBig",
    "bladeDive": "thrust",
    "airPunch": "woodSwing",
    "rifleAir": "rifleSwing",
    "bookAir": "book",
    "vanishAir": "smoke",
    "emberHit": "burn",
    "wolfStab": "maul",
    "petBite": "bite",
    "bladeStab": "impale",
    "fang": "nip",
    "deepKick": "thump",
    "bookThud": "thump",
    "dragonWin": "fireball",
    "mummyCall": "moan",
    "wolfCommand": "whistle",
    "skyStrike": "strike",
    "blast": "boom",
    "graveSlam": "slam",
    "earthRoll": "quake",
    "packHowl": "howl",
    "alphaHowl": "wolfhowl",
    "gargoyleCall": "roar", "lurkerCall": "growl", "tombCall": "moan",
    "giantCall": "groan", "fangCall": "hiss", "shadeCall": "rasp",
    "harvestCall": "rasp", "deepCall": "gurgle", "drakeCall": "drake", "wolfSnarl": "snarl"
  };
  for (const [cue, base] of Object.entries(alternatives)) SFX[cue] = SFX[base];
  const TUNED = new Set(['jaggyAir', 'jraculaAir', 'cryJohn', 'cryJane', 'cryJones', 'cryJaggy', 'cryJuno', 'cryJragon', 'cryJracula', 'cryJacques', 'dolllaugh', 'sayTux', 'gong', 'bellToll', 'sayWitch', 'sayBaron', 'witchlaugh', 'sayPilgrim', 'sayTeacher', 'sayDealer', 'sayMurderer', 'sayWoman', 'sayHulk', 'sayPharaoh', 'sayOldman', 'sayCount', 'sayDreamer', 'sayCommander', 'teleport', 'teleportIn', 'cubeCharge', 'cubePulse', 'sayDrake', 'sayGod', 'sayReaper', 'sayJack', 'sayFrank', 'sayShin', 'cryJupiter', 'cryJasper', 'cryJackson', 'cryJerome', 'whistle', 'neigh', 'jutsu', 'ready', 'reward', 'pick', 'heal', 'pickup', 'stage', 'wave', 'boss', 'over', 'win', 'special', 'jump', 'empty', 'chant', 'heaven']);      // menu and music cues always play at the same pitch
  // how loud each one plays, measured so that they all sit at the right level above the music
  const LEVEL = { greyClaw: 2.2, crawlClimb: 1.6, crawlCall: 1.5, crawlDrop: 1.5, crawlLand: 1.8, crawlBite: 2, limbWind: 1.5, limbStretch: 1.4, limbHit: 1.5, wormDig: 1.2, wormRumble: 1.1, wormBite: 1.3, rifleShot: 1.2, rifleButt: 1.7, commanderClaw: 1.8, tendrilWind: 1.4, tendrilLash: 1.4, tendrilStretch: 1.2, onFlesh: 2.1, onBone: 1.9, onMetal: 1.7, onStone: 2.5, onWood: 2.4, onSlime: 1.9, onCloth: 2.1, onGhost: 2.1, onScale: 3.1, heft: .8, blunt: 3, slap: 3.7, staffHit: 3.6, maul: 2.2, woodSwing: 2.4, katana: 2, wetClaw: 2.5, coldClaw: 2.4, ghostBlade: 2.2, click: 1.6, grabReach: 2.2, grabHold: 1.6, throwBody: 1.4, clownlaugh: 1.1, clownmad: 1.1, jingle: 2.4, boxhop: 2.2, boing: 1.3, dolllaugh: 1, clack: 2.6, sayTux: 1.1, clip: 2.5, smack: 2.4, clink: 3, shatter: 1.7, clank: 2.6, labThrow: 2.6, labHit: 2.6, fuse: 1.5, cough: 1.5, gas: 2.5, iceburst: 1.8, giggle: 1.1, hoe: 2.4, hoeBig: 1.3, till: 2.6, snap: 2, snapBig: 1.5, lashHit: 2.3, ropeWhirl: 2.8, whistle: 2.1, neigh: 1.6, hoof: 1.3, poof: 1.8, cryJasper: .75, rapier: 2.3, rapierBig: 1.8, pierce: 3.1, anchorThrow: 1.2, anchorHit: 1.8, anchorWake: 1.2, anchorLand: 1.3, ropePull: 3.6, anchorGrab: 3.6, anchorSwing: 1.1, lash: 2.6, volt: 1.5, voltBig: 1.1, voltHit: 2.5, joltcast: 2.1, joltHit: 1.45, joltstrike: 1.2, pistol: 1.8, flintlock: 2.4, scythe: 2, scytheWhirl: 2.6, reaperCall: .7, shriek: 2.6, sayReaper: 1.6, sayJack: 1.6, sayFrank: 1.3, sayShin: 1.4, squelch: 1.2, skitter: 4, caw: .5, cryJacques: .62, tornado: 2, gustHit: 2.1, nature: 2.6, spiritGuard: 1.9, stoneHum: 2.8, hammerHit: 2.1, shroud: 2.4, guard: 1.9, guardSoft: 1.9, crit: 1.35, goldblade: 1.6, goldcut: 1.7, kickwhirl: 2.2, lightbeam: 2, holybolt: 1.7, blowdart: 2, dartHit: 2.2, wolfhowl: .75, ricochet: 3.4, gong: 1.7, tick: 7, ko: 1.25, sayHulk: 1.3, sayPharaoh: 2.7, sayOldman: 2.5, sayCount: 2.4, sayDreamer: 2, drake: .95, sayDrake: 1, sayGod: 1.1, firebeam: 1.3, firehum: .9, boltcharge: 1.7, cryJohn: 1.2, cryJane: .8, cryJones: 1.8, cryJaggy: .8, cryJerome: 1.9, cryJuno: 1.7, cryJragon: .7, cryJracula: 1.5, groan: 1.5, moan: .8, rattle: 2.6, snarl: .75, hiss: 1.3, cackle: 1.2, wail: .45, gurgle: 1.5, choke: 1,
    falling: .75, creak: 5, heart: 1.1, bones: 1.8, scream: 1.4, tear: 1.6, growl: .8, talon: 2.1, cloak: 2, squeak: 2.4, batswarm: 1.9, grasp: .85, snatch: 2.1, nip: 3.1, gulp: 1.25, kunai: 3, kunaiBig: 1.6, nick: 3.4, starThrow: 3.2, starHit: 3.2, kunaiThrow: 2.2, kunaiLand: 4, kunaiGrab: 4.5, blink: 2.5, jutsu: 2.2, smoke: 1.7, dashcut: 1.6, book: 2.5, bookBig: 1.9, soulcall: 1.3, chant: .85, heaven: 1.55, thump: 3.1, holyhit: 3.2, slash: 1.27, slashBig: 1.38, flurry: 3.05, dive: 1.27, impale: 3.15, unsheathe: 1.62, rusty: 1.75, claw: 1.33, clawBig: 1.44, energySword: 1.62, thrust: 1.39, slide: 1.7, palm: 1.19, charge: 2.54, axe: 1.76, axeBig: 1.74, staff: 2.56, staffBig: 2.24, rifleSwing: 3.85, fist: 2.72, wrap: 2.29, tentacle: 2.62, giant: 1.58, ghost: 1.09, bite: 2.89, bark: 2.23, hit: 4.91, cut: 3.12, rake: 2.39, chop: 2.44, crack: 6.52, thunk: 6.87, pock: 4.07, fizz: 2.92, burn: 2.52, rifle: 2.72, machinegun: 4.02, lever: 2.69, crossbow: 4.02, bow: 4.36, bolt: 2.12, lob: 2.17, grenade: 1.76, rockHit: 6.24, whip: 0.95, grab: 1.62, fireSmall: 2.51, fireball: 1.73, flames: 1.23, pillar: 2.3, boom: 1.54, zap: 1.4, electricDash: 1.64, strike: 1.29, thunder: 2.85, hurl: 1.42, quake: 1.01, blizzard: 1.18, frost: 1.64, tide: 2.9, slam: 2.5, cast: 1.27, soul: 1.47, spit: 3.47, sunCharge: 1.55, sunbeam: 1.77, summon: 1.45, howl: 0.96, roar: 1.52, raise: 1.75, holy: 1.13, spirit: 0.99, special: 2, jump: 4.57, leap: 4.34, pounce: 3.57, swoop: 1.67, suck: 5.45, bat: 1.37, hurt: 3.99, fall: 5.18, die: 4.48, bossdie: 3.33, ready: 0.82, reward: 0.76, pick: 1.09, heal: 1.07, pickup: 1.26, empty: 9.83, stage: 1.62, wave: 3.21, boss: 4.5, over: 1.33, win: 0.55 };
  for (const name of Object.keys(SFX)) if (name.startsWith('cry')) TUNED.add(name);
  const UNDER = new Set(['onFlesh', 'onBone', 'onMetal', 'onStone', 'onWood', 'onSlime', 'onCloth', 'onGhost', 'onScale', 'heavyHit', 'heft']);      // these only add to another sound: the first to go when much is happening
  const last = {}; let busy = [];
  function play(n, p, v) {      // p = pitch (1 = as written, lower = bigger), v = loudness
    const t = ac.currentTime; if (t - (last[n] == null ? -9 : last[n]) < .045) return;      // the same blow on five enemies is one sound
    busy = busy.filter(e => e > t); if (busy.length > (UNDER.has(n) ? 9 : 14) && !TUNED.has(n)) return; busy.push(t + .3); last[n] = t;
    PF = (p || 1) * (TUNED.has(n) ? 1 : rnd(.93, 1.07)); VF = (v == null ? 1 : v) * (LEVEL[n] || 1);      // never exactly the same twice
    try { if (!sample(n, v == null ? 1 : v)) SFX[n](); } finally { PF = VF = 1; }
  }

  // ---- THE VOICES OF THE FIGHTERS: the shout of the Ultimate (cryJohn, cryJane ...) and nothing else.
  function shout(id, pitch) { const n = 'cry' + id[0].toUpperCase() + id.slice(1); if (!SFX[n]) return; last[n] = -9; play(n, original ? pitch : 1, 1.12); }

  // ------------------------------------------------------------------ music
  const SC = { min: [0, 2, 3, 5, 7, 8, 10], phr: [0, 1, 4, 5, 7, 8, 10], dor: [0, 2, 3, 5, 7, 9, 10], dim: [0, 1, 3, 4, 6, 7, 9, 10], chrom: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11] };
  const THEMES = [
    { tempo: 66, root: 45, scale: SC.min, bass: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], bassEvery: 8, prog: [0, 5, 3, 4], lead: 'bell', density: .22, perc: 'heart' },
    { tempo: 88, root: 40, scale: SC.phr, bass: [0, 0, 0, 0, 0, 0, 1, 0], bassEvery: 4, prog: [0, 1, 0, 4], lead: 'reed', density: .28, perc: 'drum' },
    { tempo: 78, root: 38, scale: SC.dor, bass: [0, 0, 0, 0], bassEvery: 8, prog: [0, 3, 6, 4], lead: 'pizz', density: .24, perc: 'tom' },
    { tempo: 58, root: 36, scale: SC.dim, bass: [0, 0], bassEvery: 16, prog: [0, 1, 0, 3], lead: 'drip', density: .3, perc: 'heart' },
    { tempo: 76, root: 37, scale: SC.dim, bass: [0, 0, 3, 0, 0, 0, 1, 0], bassEvery: 4, prog: [0, 3, 1, 4], lead: 'glitch', density: .26, perc: 'pulse' },      // the laboratory: clockwork that has lost count
    { tempo: 72, root: 43, scale: SC.phr, bass: [0, 0, 0, 0], bassEvery: 8, prog: [0, 1, 5, 1], lead: 'box', density: .34, perc: 'heart' },
    { tempo: 60, root: 38, scale: SC.phr, bass: [0, 0, 0, 0], bassEvery: 8, prog: [0, 1, 0, 5], lead: 'pizz', density: .3, perc: 'tom' },      // the village: plucked strings and one slow drum
    { tempo: 82, root: 38, scale: SC.min, bass: [0, 0, 4, 0], bassEvery: 4, prog: [0, 5, 6, 4], lead: 'reed', density: .3, perc: 'tom' },      // the harbour: a sea song in a minor key
    { tempo: 104, root: 34, scale: SC.chrom, bass: [0, 0, 6, 0, 0, 0, 6, 1], bassEvery: 2, prog: [0, 6, 1, 7], lead: 'glitch', density: .4, perc: 'pulse' },
    { tempo: 84, root: 33, scale: SC.phr, bass: [0, 0, 0, 1, 0, 0, 4, 1], bassEvery: 4, prog: [0, 5, 1, 4], lead: 'choir', density: .3, perc: 'drum' },      // Fallen Heaven: a choir gone wrong over war drums
    { tempo: 62, root: 42, scale: SC.min, bass: [0, 0, 0, 0], bassEvery: 8, prog: [0, 5, 3, 4], lead: 'pizz', density: .2, perc: 'heart' }      // The Road: a few plucked notes and a heartbeat
    , { tempo: 70, root: 40, scale: SC.dim, bass: [0, 0, 0, 0, 3, 0, 0, 0], bassEvery: 6, prog: [0, 3, 0, 1], lead: 'drip', density: .32, perc: 'tom' },      // the swamp: something dripping, something drumming
    { tempo: 68, root: 38, scale: SC.min, bass: [0, 0, 4, 0], bassEvery: 8, prog: [0, 5, 3, 6], lead: 'choir', density: .26, perc: 'heart' },      // the castle: a choir behind the walls
    { play: playFair, step: .158 }      // the carnival: a steam organ that goes on without anybody at it
    , { tempo: 76, root: 37, scale: SC.dim, bass: [0, 0, 0, 1, 0, 0, 6, 0], bassEvery: 4, prog: [0, 1, 0, 6], lead: 'drip', density: .24, perc: 'pulse' }      // the sector: a signal nobody answers over a machine that is still running
    , { tempo: 92, root: 43, scale: [0, 2, 4, 7, 9], bass: [0, 0, 3, 0], bassEvery: 8, prog: [0, 3, 1, 3], lead: 'pizz', density: .3, perc: 'tom' }      // the tutorial: a sunny morning, the only friendly tune of the game
  ];

  // THE MAIN MENU: an old music box plays a slow waltz in D minor at the edge of the graveyard. Bars of six quavers, 32 bars; - = the last note rings on
  const BOX = [
    '81 - 77 - 74 -', '76 77 - - 81 -', '82 - 81 - 79 -', '81 - - - 77 -', '79 - 77 - 74 -', '79 - 82 - 86 -', '85 - - 81 - 76', '81 - - - - -',
    '81 - 77 - 74 -', '76 77 - - 81 -', '82 - 81 - 79 -', '81 - - - 77 -', '86 - 82 - 77 -', '79 - 82 - 81 79', '77 - 76 - 73 -', '74 - - - - -',
    '81 - 84 - 81 -', '79 - - 76 - 79', '82 - 81 - 79 -', '77 - - - 74 -', '86 - 84 - 82 -', '81 - 79 - 77 -', '76 - 79 - 82 -', '81 - - - 73 -',
    '81 - 77 - 74 -', '76 77 - - 81 -', '82 - 81 - 79 -', '86 - - - 81 -', '82 - 79 - 77 -', '76 - 79 - 82 -', '81 - 76 - 73 -', '74 - - - - -'].map(b => b.split(' ').map(n => +n || 0));
  const CH = { Dm: [38, 57, 62, 65], Gm: [43, 58, 62, 67], Bb: [34, 58, 62, 65], A: [33, 57, 61, 64], F: [41, 57, 60, 65], C: [36, 55, 60, 64], E: [40, 55, 58, 64] }, HARM = 'Dm Dm Gm Dm Bb Gm A A Dm Dm Gm Dm Bb Gm A Dm F C Gm Dm Bb F E A Dm Dm Gm Dm Bb E A Dm'.split(' ');
  // The live remaster reads the original BOX, CH and HARM tables and uses the same clock.
  let boxRoom;
  function makeBoxRoom(out) {
    if (!ac.createConvolver) return null;
    const room = ac.createConvolver(), wet = ac.createGain();
    const ir = ac.createBuffer(2, Math.round(ac.sampleRate * 1.55), ac.sampleRate);
    // Keep the room independent of the game and effect random number streams.
    let seed = 126;
    for (let ch = 0; ch < 2; ch++) {
      const y = ir.getChannelData(ch);
      let a = 0;
      for (let i = Math.round(.018 * ac.sampleRate); i < y.length; i++) {
        seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
        const t = i / ac.sampleRate;
        a += (.34 / (1 + t * 4)) * (seed / 2147483648 - 1 - a);
        y[i] = a * Math.exp(-4.7 * t);
      }
      for (const [delay, gain] of [[.023, .93], [.041, -.73], [.065, .54]])
        y[Math.round((delay + ch * .004) * ac.sampleRate)] += gain;
    }
    room.buffer = ir; wet.gain.value = .53;
    room.connect(wet); wet.connect(out);
    return room;
  }
  function boxBus(pan, send) {
    const p = ac.createStereoPanner ? ac.createStereoPanner() : ac.createGain();
    if (p.pan) p.pan.value = pan;
    p.connect(synth);
    if (boxRoom) {
      const g = ac.createGain(); g.gain.value = send;
      p.connect(g); g.connect(boxRoom);
    }
    return p;
  }
  function partial(out, f, t, volume, attack, decay, type = 'sine', drift = 0) {
    if (f > .44 * ac.sampleRate) return;
    const osc = ac.createOscillator(), g = ac.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(f + drift, t);
    if (drift) osc.frequency.exponentialRampToValueAtTime(f, t + attack + .046);
    g.gain.setValueAtTime(0, t);
    g.gain.linearRampToValueAtTime(volume, t + attack);
    g.gain.exponentialRampToValueAtTime(.00002, t + attack + decay);
    osc.connect(g); g.connect(out); osc.start(t); osc.stop(t + attack + decay + .005);
  }
  function combNote(f, t, q) {
    const out = boxBus(Math.max(-.24, Math.min(.24, (f - 620) / 1300)), .82);
    const v = q === 0 ? 1 : .92;
    // Short inharmonic modes over a longer ringing fundamental and a soft mechanical click.
    for (const [ratio, level, decay] of [[1,.147,2.12],[1.0014,.032,1.23],[2.006,.028,.64],[3.012,.041,.59],[5.39,.017,.205],[8.12,.008,.083]])
      partial(out, f * ratio, t, level * v, .0024, decay, 'sine', ratio * .85);
    partial(out, 860, t, .023, .0007, .024, 'triangle', 390);
    partial(out, 257, t, .018, .001, .087);
  }
  function bowed(f, t, dur, v, pan, attack) {
    const out = boxBus(pan, 1.06);
    for (const side of [-1, 1]) {
      const o = ac.createOscillator(), g = ac.createGain(), filter = ac.createBiquadFilter();
      o.type = 'sawtooth'; o.frequency.value = f;
      o.detune.value = side * 3;
      filter.type = 'lowpass'; filter.Q.value = .4;
      filter.frequency.setValueAtTime(520, t);
      filter.frequency.linearRampToValueAtTime(Math.min(f * 4, 1750), t + attack);
      filter.frequency.linearRampToValueAtTime(540, t + dur);
      const lfo = ac.createOscillator(), width = ac.createGain();
      lfo.frequency.value = side === 1 ? 4.85 : 5.21;
      width.gain.setValueAtTime(0, t); width.gain.linearRampToValueAtTime(8, t + attack);
      lfo.connect(width); width.connect(o.detune);
      g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v * .57, t + attack);
      g.gain.exponentialRampToValueAtTime(.0001, t + dur + .28);
      o.connect(filter); filter.connect(g); g.connect(out);
      for (const src of [o, lfo]) { src.start(t); src.stop(t + dur + .3); }
    }
  }
  function boxArrangement(s, t, q, part, turn, st, c, n, full) {
    if (n) {
      const f = mtof(n), u = t + (q ? MR() * .018 : 0);
      combNote(f, u, q);
      if (part === 3 || turn && part === 1) bowed(f/2, u, st*2.4, .042, -.25, .09);
    }
    if (full && q === 0) {
      const out = boxBus(-.06, .32), f = mtof(c[0]);
      for (const [m,v] of [[1,.185],[2,.078],[3,.036],[4,.021],[6,.011]])
        partial(out, f*m, t, v, .019, st*(6.2-.56*m), 'sine', 1.4*m);
    }
    if (full && (q === 2 || q === 4)) for (const k of [1,2,3]) {
      const f = mtof(c[k]), u = t+k*.008, out = boxBus((k-2)*.32, .55);
      partial(out, f, u, .062, .005, .46, 'triangle');
      partial(out, 2.002*f, u, .022, .004, .205);
    }
    if (q === 0 && (part >= 2 || turn)) for (const [k,d] of [[1,-7],[2,6],[3,-3]])
      bowed(mtof(c[k])*2**(d/1200), t, st*6.4, part === 2 ? .039 : .029, (k-2)*.42, st*2);
    if (s % 48 === 0) {
      const out = boxBus(.13, 1.18);
      for (const [m,v,d] of [[1,.128,5],[2.01,.067,3.4],[2.76,.052,2.4],[5.4,.025,1.2],[6.82,.011,.63]])
        partial(out,146.8*m,t,v,.006,d);
    }
  }

  function playMenu(s, t) {
    const bar = Math.floor(s / 6) % 32, q = s % 6, part = bar >> 3, turn = Math.floor(s / 192), st = stepTime(), c = CH[HARM[bar]], n = BOX[bar][q], full = part > 0 || turn > 0;
    if (!original) boxArrangement(s, t, q, part, turn, st, c, n, full);
    else {
      if (n) {      // the box itself: a clear pluck, its overtone, and the little click of the comb. A note now and then comes a hair late: the spring is nearly run down
        const f = mtof(n), u = t + (q ? MR() * .018 : 0); tone(f, 1.7, { t: u, type: 'sine', vol: .15, send: .55 }); tone(f * 3.01, .5, { t: u, type: 'sine', vol: .036, send: .4 }); tone(f * 5.4, .12, { t: u, type: 'sine', vol: .02 }); if (part === 3 || turn && part === 1) tone(f / 2, st * 2.4, { t: u, type: 'sawtooth', vol: .034, lp: 1500, attack: .09, vib: 5.2, send: .6 });      // a fiddle joins in an octave below
      }
      if (full) {
        if (q === 0) { tone(mtof(c[0]), st * 5.2, { t, type: 'sawtooth', vol: .2, lp: 260, attack: .05 }); tone(mtof(c[0]), st * 5, { t, type: 'sine', vol: .16, attack: .05 }); }
        if (q === 2 || q === 4) for (const k of [1, 2, 3]) tone(mtof(c[k]), .3, { t: t + k * .008, type: 'triangle', vol: .055, lp: 1300, send: .3 });
      }
      if (q === 0 && (part >= 2 || turn)) for (const [k, d] of [[1, -7], [2, 6], [3, -3]]) tone(mtof(c[k]), st * 6.4, { t, type: 'sawtooth', vol: part === 2 ? .042 : .03, lp: 620, attack: st * 2, detune: d, vib: 4.6, send: .6 });      // and a choir behind the hill
      if (s % 48 === 0) { const b = 146.8; [[1, .16, 5], [2.01, .07, 3.4], [2.76, .05, 2.4], [5.4, .02, 1]].forEach(([m, v, d]) => tone(b * m, d, { t, type: 'sine', vol: v, send: .7 })); }      // the church bell
    }
    if (s % 24 === 0) noise(st * 26, { t, type: 'bandpass', f: 300 + MR() * 160, slide: 180 + MR() * 260, q: 1.6, vol: .05, attack: st * 11 });      // wind
    if (turn % 2 === 0 && s % 192 === 90) { tone(330, 1.5, { t, slide: 210, type: 'triangle', vol: .035, lp: 900, attack: .5, vib: 5, send: .9 }); tone(540, 1.3, { t: t + 1.45, slide: -190, type: 'triangle', vol: .03, lp: 900, attack: .1, vib: 5, send: .9 }); }      // something far away
  }
  // THE CARNIVAL: a small waltz of its own in A minor for a steam organ with a leak. 16 bars of six quavers
  function playFair(s, t) {
    const FAIR = playFair.b || (playFair.b = ['76 75 76 72 69 72', '76 - 81 - 76 -', '74 73 74 71 68 71', '74 - 80 - 76 -', '77 76 77 74 69 74', '76 - 72 - 69 -', '70 - 74 - 77 76', '76 - - - 68 -', '81 80 81 76 72 76', '81 - 84 - 81 -', '80 79 80 76 71 76', '80 - 83 - 80 -', '77 81 86 85 86 81', '84 - 81 - 76 -', '75 - 76 - 71 68', '69 - - - - -'].map(b => b.split(' ').map(n => +n || 0))), C = { Am: [33, 57, 60, 64], E: [40, 56, 59, 64], Dm: [38, 57, 62, 65], Bb: [34, 58, 62, 65] }, H_ = 'Am Am E E Dm Am Bb E Am Am E E Dm Am E Am'.split(' ');
    const bar = Math.floor(s / 6) % 16, q = s % 6, turn = Math.floor(s / 96), st = stepTime(), c = C[H_[bar]], n = FAIR[bar][q], thin = !boss && turn % 3 === 2, sag = 1 - .012 * Math.max(0, Math.sin(s * .13));      // (the pressure drops now and then, and the pitch with it)
    if (n && !(thin && bar % 4 > 1)) { const f = mtof(n) * sag, L = st * (FAIR[bar][(q + 1) % 6] ? 1.1 : 2.2); tone(f, L, { t, type: 'square', vol: .036, lp: 2600, attack: .012, vib: 6.4, send: .4 }); tone(f * 2.006, L, { t, type: 'triangle', vol: .05, attack: .012, vib: 6.1, send: .4 }); noise(.03, { t, type: 'bandpass', f: Math.min(6000, f * 3), q: 2, vol: .03 }); if (boss || turn % 2) tone(f / 2, L, { t, type: 'sawtooth', vol: .026, lp: 1100, attack: .02, detune: 9 }); }
    if (q === 0) { tone(mtof(c[0]), st * 2.4, { t, type: 'triangle', vol: .2, lp: 500, attack: .012 }); tone(mtof(c[0]) / 2, st * 2, { t, type: 'sine', vol: .16, attack: .012 }); if (boss) noise(.12, { t, f: 300, slide: 60, vol: .22 }); } else if (q % 2 === 0) { for (const k of [1, 2, 3]) tone(mtof(c[k]) * sag, st * .9, { t, type: 'square', vol: .017, lp: 1500, attack: .01, detune: (k - 2) * 8, send: .3 }); if (boss) noise(.04, { t, type: 'highpass', f: 5000, vol: .05 }); }
    if (s % 48 === 24) tone(mtof(64 + (turn % 3) * 5), 1.6, { t, slide: 60, type: 'triangle', vol: .024, lp: 900, attack: .5, vib: 5, send: .9 }); if (s % 24 === 0) noise(st * 26, { t, type: 'bandpass', f: 340, slide: 180, q: 1.6, vol: .04, attack: st * 10 });      // somebody far off who may be laughing, and the wind
  }
  THEMES.menu = { play: playMenu, step: .295 };

  function stepTime() { if (theme.step) return theme.step * (boss ? .82 : 1); return 60 / (theme.tempo * (boss ? 1.18 : 1)) / 4; }
  function note(deg, oct) { const sc = theme.scale; const o = Math.floor(deg / sc.length); return theme.root + 12 * (oct + o) + sc[((deg % sc.length) + sc.length) % sc.length]; }

  function playStep(s, t) {
    if (theme.play) { theme.play(s, t); return; } const T = theme, st = stepTime(), bar = s % 32;
    // bass
    if (s % T.bassEvery === 0) {
      const off = T.bass[(s / T.bassEvery) % T.bass.length] || 0, d = T.prog[Math.floor(s / 32) % T.prog.length] + off, f = mtof(note(d, 0));
      tone(f, st * T.bassEvery * .95, { t, type: stageI === 6 ? 'square' : 'sawtooth', vol: .26, lp: stageI === 6 ? 420 : 300, attack: .02 });
    }
    // pad on bar start
    if (bar === 0) {
      const d = T.prog[Math.floor(s / 32) % T.prog.length];
      [0, 2, 4].forEach((k, i) => tone(mtof(note(d + k, 1)), st * 32, { t, type: 'sawtooth', vol: .07, lp: stageI === 3 ? 500 : 800, attack: st * 8, detune: (i - 1) * 9, send: .25 }));
      if (stageI >= 3) tone(mtof(note(d + 1, 1)), st * 32, { t, type: 'sine', vol: .06, attack: st * 10 });   // dissonant minor 2nd
    }
    // lead
    if (s % 2 === 0 && MR() < T.density * (boss ? 1.3 : 1)) {
      const d = pick([0, 1, 2, 3, 4, 5, 6, 7, 9]) + T.prog[Math.floor(s / 32) % T.prog.length];
      if (T.lead === 'bell') tone(mtof(note(d, 2)), 2.2, { t, type: 'sine', vol: .12, send: .6 }), tone(mtof(note(d, 2)) * 2.76, .8, { t, type: 'sine', vol: .03, send: .5 });
      else if (T.lead === 'reed') tone(mtof(note(d, 2)), st * 3, { t, type: 'sawtooth', vol: .07, lp: 1800, vib: 5.5, attack: .03, send: .35 });
      else if (T.lead === 'pizz') tone(mtof(note(d, 2)), .25, { t, type: 'triangle', vol: .16, send: .4 });
      else if (T.lead === 'box') { const f = mtof(note(d, 3)); tone(f, 1.1, { t, type: 'sine', vol: .1, send: .5 }); tone(f * 4.02, .25, { t, type: 'sine', vol: .03, send: .4 }); if (s % 16 === 0) tone(f * .749, 1.2, { t: t + st, type: 'sine', vol: .07, send: .5 }); }   // a music box that has not been wound for years
      else if (T.lead === 'choir') { const f = mtof(note(d, 1)); [1, 1.5, 2.01].forEach((k, i) => tone(f * k, st * 7, { t, type: 'sawtooth', vol: .05 - i * .012, lp: 900, attack: st * 2, vib: 5, send: .6 })); }
      else if (T.lead === 'drip') { tone(mtof(note(d, 3)), .5, { t, type: 'sine', vol: .12, slide: -40, send: .8 }); }
      else tone(mtof(note(d, 2) + pick([0, 1, 6])), st * 1.5, { t, type: 'square', vol: .06, lp: 2400, send: .3 });
    }
    // extra stage texture
    if (stageI === 2 && s % 64 === 40 && MR() < .6) { tone(mtof(note(2, 2)), .5, { t, type: 'sine', slide: -60, vol: .14, send: .6 }); tone(mtof(note(2, 2)) * .9, .5, { t: t + .6, type: 'sine', slide: -40, vol: .12, send: .6 }); } // owl
    if (stageI === 6 && s % 4 === 0 && MR() < .35) noise(.06, { t, type: 'highpass', f: 5000, vol: .1 });   // glitchy static
    // percussion
    const p = T.perc;
    if (p === 'heart' && (s % 16 === 0 || s % 16 === 3)) tone(60, .25, { t, slide: -30, vol: .45 });
    if (p === 'drum') { if (s % 8 === 0) tone(90, .22, { t, slide: -40, vol: .4 }); if (s % 8 === 4 || s % 16 === 6) noise(.08, { t, type: 'bandpass', f: 1200, vol: .25 }); }
    if (p === 'tom') { if (s % 16 === 0) tone(80, .3, { t, slide: -30, vol: .35 }); if (s % 16 === 10) tone(110, .2, { t, slide: -40, vol: .25 }); }
    if (p === 'pulse') { if (s % 4 === 0) tone(55, .15, { t, slide: -20, vol: .4 }); if (s % 4 === 2) noise(.04, { t, type: 'highpass', f: 6000, vol: .1 }); }
    if (boss) {
      if (s % 8 === 0) tone(70, .25, { t, slide: -35, vol: .42 });
      if (s % 8 === 4) noise(.1, { t, type: 'bandpass', f: 900, vol: .25 });
      if (s % 2 === 1) noise(.03, { t, type: 'highpass', f: 7000, vol: .06 });
    }
  }
  function sched() {
    if (!ac || !theme) return;
    bus = synth; try { while (nextT < ac.currentTime + .35) { playStep(step, Math.max(nextT, ac.currentTime)); nextT += stepTime(); step++; } } finally { bus = sfxG; }      // the music has its own volume
  }

  window.NBAudio = {
    resume() { if (init() && ac.state !== 'running') ac.resume(); }, sleep(on) { if (ac) { if (on) ac.suspend(); else ac.resume(); } },
    get effectsReady() { return ready; }, hasSample(name) { return effects.has(name); }, get recordedMusic() { return !!track; },
    count: 0, sfx(n, pitch, vol) { this.count++; if (ac && sfxOn && SFX[n]) play(n, pitch, vol); }, names: Object.keys(SFX),
    say(id, pitch) { if (ac && sfxOn) shout(id, pitch); },
    music(i, isBoss) {
      if (!init()) { stageI = i; return; }
      if (theme === THEMES[i] && boss === !!isBoss) return;
      silence();
      synth = ac.createGain(); synth.connect(musG);
      synthEcho = echo(synth);
      boxRoom = i === 'menu' && !original ? makeBoxRoom(synth) : null;
      const key = scoreKey(i, isBoss);
      if (!original && key) stageMusic(key);
      theme = THEMES[i]; stageI = i; boss = !!isBoss; if (isBoss) step = Math.ceil(step / 32) * 32; else step = 0;
      nextT = ac.currentTime + .1; if (!timer) timer = setInterval(sched, 80);
    },
    stopMusic() { theme = null; silence(); },
    setSfx(on) { sfxOn = !!on; setGains(); },
    setMusic(on) { musicOn = !!on; setGains(); },
    setVol(which, v) { v = Math.max(0, Math.min(1, v)); if (which === 'sfx') vS = v; else vM = v; setGains(); }, vol(which) { return which === 'sfx' ? vS : vM; },
    get playing() { return !!theme; },
    toggleMute() { const mute = sfxOn || musicOn; sfxOn = !mute; this.setMusic(!mute); return mute; },
    get sfxOn() { return sfxOn; }, get musicOn() { return musicOn; },
    get muted() { return !sfxOn && !musicOn || !vS && !vM; }
  };
})();
