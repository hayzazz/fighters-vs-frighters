// Run with node extras/tests/audio.cjs after building. Simulates scheduling and decode
// failures without a browser. Format and signal checks run in grave_audio.py.
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict');
const read = path => fs.readFileSync(path, 'utf8');
const requests = [], starts = [];
const param = () => ({ value: 0, setValueAtTime() {}, cancelScheduledValues() {},
  linearRampToValueAtTime() {}, exponentialRampToValueAtTime() {} });
const make = () => ({ gain: param(), frequency: param(), playbackRate: param(),
  delayTime: param(), detune: param(), Q: param(), threshold: param(), knee: param(),
  ratio: param(), attack: param(), release: param(), connect() {},
  start() { starts.push(this); }, stop() { this.stopped = true; } });
let ac, fail = false, schedule;
class Context {
  constructor() { ac = this; this.state = 'running'; this.sampleRate = 24000; this.currentTime = 1; }
  createBuffer(_, n) { return { getChannelData: () => new Float32Array(n) }; }
  async decodeAudioData(bytes) {
    if (fail) throw Error('broken');
    assert(bytes.byteLength > 100);
    return { decoded: true, duration: 125, sampleRate: 24000, getChannelData: () => new Float32Array([0,.1]) };
  }
}
for (const type of ['DynamicsCompressor','WaveShaper','Gain','Delay','BufferSource','Oscillator','BiquadFilter'])
  Context.prototype['create'+type] = make;
const document = { createElement: () => ({remove() {}}), head: {appendChild: tag => requests.push(tag)} };
const context = vm.createContext({document, window: {AudioContext: Context}, atob,
  setInterval(fn) { schedule = fn; return 1; }, clearInterval() { schedule = null; }});
function deliver(missing = false) {
  const tag = requests.shift();
  if (missing) { tag.onerror(); return; }
  const script = read(tag.src);
  for (const dir of ['extras/release/', 'extras/desktop/game/']) assert(read(dir+tag.src) === script);
  document.currentScript = tag;
  vm.runInContext(script, context);
  document.currentScript = null;
  tag.onload();
  return tag.bank;
}
const tick = () => new Promise(resolve => setImmediate(resolve));
async function test() {
  vm.runInContext('Math.random = () => {throw Error("shared dice")}', context);
  vm.runInContext(read('js/audio.js'), context);
  const a = context.window.NBAudio;
  a.resume();
  assert.equal(requests.length, 2);
  a.sfx('slash');
  assert(starts.length && !starts.at(-1).buffer?.decoded);
  const bank = {...deliver(), ...deliver()};
  await a.effectsReady;
  assert.deepEqual(Object.keys(bank).sort(), Array.from(a.names).sort());
  for (const [, name] of read('js/game.js').matchAll(/AU\.sfx\('([a-zA-Z]+)'(?!\s*\+)/g))
    assert(bank[name], name);
  for (const id of 'john jane jones jaggy jerome juno jragon jracula jacques jasper jackson jupiter'.split(' ')) {
    ac.currentTime += 1;
    const before = starts.length;
    a.say(id,1);
    assert.equal(starts.length, before+1, id);
    assert(starts.at(-1).buffer.decoded);
  }
  for (const name of Object.keys(bank)) {
    assert(a.names.includes(name) && a.hasSample(name), name);
    let last;
    for (let i = 0; i < 6; i++) {
      ac.currentTime += 126;
      const before = starts.length;
      a.sfx(name); a.sfx(name);
      assert.equal(starts.length, before+1);
      const b = starts.at(-1).buffer;
      assert(b.decoded, name);
      // Single performances stay fixed. Other cues rotate.
      if (last) assert.equal(b === last, ['sayBaron', 'sayWitch', 'packHowl', 'alphaHowl', 'howl', 'wolfhowl'].includes(name), name);
      if (name === 'alphaHowl') {
        assert.equal(starts.at(-1).playbackRate.value, 1);
        ac.currentTime += .2;
        a.sfx('packHowl');
        assert.equal(starts.length, before+1);
      }
      last = b;
    }
  }
  ac.currentTime += 1;
  const before = starts.length;
  for (let k = 0; k < 20; k++) a.sfx('cut');
  assert.equal(starts.length, before+1);
  a.toggleMute(); a.sfx('slash'); assert(a.muted && starts.length === before+1);
  a.toggleMute(); a.setVol('music', .4); assert.equal(a.vol('music'), .4);
  const stages = 'grave desert forest cavern lab harvest village harbour inferno heaven road swamp castle carnival tutorial'.split(' ');
  let loops = 0;
  a.music('menu',false);
  const beforeMenu = starts.length;
  schedule();
  assert(a.playing && !a.recordedMusic && starts.length > beforeMenu);
  assert.equal(requests.length,0);
  for (const i of stages.keys()) {
    let normalDuration;
    for (const boss of (i === 14 ? [false] : [false,true])) {
      a.music(i,boss);
      schedule();
      const key = stages[i]+(boss ? '-boss' : '');
      assert.equal(requests.length,1);
      assert.equal(requests[0].src, 'sounds/'+key+'.js');
      const data = deliver();
      await tick();
      assert(data.duration >= 60 && data.duration <= 120);
      if (boss) assert(data.duration < normalDuration);
      normalDuration = data.duration;
      assert(a.recordedMusic && starts.at(-1).loop && !schedule, key);
      loops++;
    }
  }
  a.music(1); a.music(2); deliver(); await tick(); assert(!a.recordedMusic);
  deliver(); await tick(); assert(a.recordedMusic);
  a.music(0); schedule(); deliver(); await tick();
  assert(a.recordedMusic && starts.at(-1).loop);
  const normal = starts.at(-1);
  a.music(0, true); assert(normal.stopped); deliver(); await tick();
  assert(a.recordedMusic && starts.at(-1).loopEnd < normal.loopEnd);
  a.music(0); deliver(); a.stopMusic(); await tick(); assert(!a.recordedMusic && !a.playing);
  a.music(0); deliver(true); await tick(); schedule(); assert(!a.recordedMusic && a.playing);
  fail = true; a.music(0, true); deliver(); await tick(); schedule(); assert(!a.recordedMusic && a.playing);
  a.stopMusic();
  vm.runInContext(read('js/audio.js'), context);
  const fallback = context.window.NBAudio;
  fallback.resume(); deliver(); deliver(true); await fallback.effectsReady;
  assert(!fallback.hasSample('slash'));
  fallback.sfx('slash'); assert(!starts.at(-1).buffer?.decoded);
  for (const m of read('extras/Sound-Preview.html').matchAll(/<script>([^]*?)<\/script>/g)) new vm.Script(m[1]);
  assert(!fs.existsSync('extras/release/Sound-Preview.html'));
  console.log('OK', Object.keys(bank).length, 'effects,', loops, 'loops, fallback, controls and pack copies');
}
test().catch(e => { console.error(e); process.exitCode = 1; });
