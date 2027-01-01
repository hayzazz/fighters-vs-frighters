// Capture the game's authored gesture timing and syllables for the offline renderer.
// No Web Audio nodes are created and the original fallback remains untouched.
const fs = require('node:fs'), vm = require('node:vm');
const source = fs.readFileSync('js/audio.js','utf8');
const start = source.indexOf('  const crackle =');
const voices = source.indexOf('  function voice(');
const end = source.indexOf('  const alternatives =');
const fx = source.indexOf('  const SFX =');
if (!(start > 0 && start < voices && voices < fx && fx < end)) throw Error('Check audio layout');
const render = vm.runInNewContext(`(function () {
  let seed = 121, events;
  const MR = () => ((seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296);
  const ac = {currentTime: 0};
  ${source.slice(source.indexOf('  const mtof ='), source.indexOf('  // 70%'))}
  const tone = (f,d,o={}) => events.push({kind:'tone',f,d,o});
  const noise = (d,o={}) => events.push({kind:'noise',d,o});
  const voice = (s,o={}) => events.push({kind:'voice',s,o});
  ${source.slice(start,voices)}
  ${source.slice(fx,end)}
  const cues = {};
  for (const [name, play] of Object.entries(SFX)) {
    cues[name] = [0,1,2].map(() => { events = []; play(); return events; });
  }
  return {cues, vowels:VOW};
})`);
process.stdout.write(JSON.stringify(render()));
