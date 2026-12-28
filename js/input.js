/* FIGHTERS VS FRIGHTERS - controls: which keyboard keys and controller buttons do what, saved between visits.
   window.NBInput. game.js asks it two things: "is this action held?" and "which action is this key?" */
(function () {
  // every action the player can assign, in the order the Controls screen lists them
  const ACTIONS = [['up', 'Move up'], ['down', 'Move down'], ['left', 'Move left'], ['right', 'Move right'], ['melee', 'Melee'], ['range', 'Ranged / Command'], ['jump', 'Jump'], ['dash', 'Dash'], ['block', 'Block'], ['special', 'Ultimate ability'], ['pause', 'Pause'], ['mute', 'Mute']];
  const KEYS0 = { up: ['KeyW', 'ArrowUp'], down: ['KeyS', 'ArrowDown'], left: ['KeyA', 'ArrowLeft'], right: ['KeyD', 'ArrowRight'], melee: ['KeyJ', 'KeyZ'], range: ['KeyK', 'KeyX'], jump: ['Space', null], dash: ['KeyO', null], block: ['KeyI', 'KeyE'], special: ['KeyL', 'KeyC'], pause: ['KeyP', null], mute: ['KeyM', null] };
  // LOCAL MULTIPLAYER on one keyboard: each player has a side of it. (No Shift keys: Windows pops up a message when they are tapped a lot. No key for the dash either, unless somebody picks one: a direction twice does it.) Pause and mute stay where they are
  const DUO0 = {
    k1: { up: ['KeyW', null], down: ['KeyS', null], left: ['KeyA', null], right: ['KeyD', null], melee: ['KeyF', null], range: ['KeyG', null], jump: ['Space', null], dash: [null, null], block: ['KeyE', null], special: ['KeyT', null] },
    k2: { up: ['ArrowUp', null], down: ['ArrowDown', null], left: ['ArrowLeft', null], right: ['ArrowRight', null], melee: ['KeyK', 'Numpad1'], range: ['KeyL', 'Numpad2'], jump: ['KeyJ', 'Numpad0'], dash: [null, null], block: ['KeyU', 'NumpadDecimal'], special: ['Semicolon', 'Numpad3'] }
  };
  const PAD0 = { up: 12, down: 13, left: 14, right: 15, melee: 0, range: 2, jump: 3, dash: 1, special: 4, block: 5, pause: 9, mute: 8 };      // numbers of the browser's "standard" controller layout: 0-3 face buttons, 4-7 shoulders, 8-9 back/start, 10-11 sticks, 12-15 d-pad
  const PAD80 = { ...PAD0, melee: 2, range: 3, jump: 0, special: 1 }, PAD81 = { ...PAD0, special: 1 }, PADV = 3;      // the defaults up to v80 and in v81. A saved layout carries the number PADV, so that somebody who picks an old layout himself keeps it
  const NAMES = {
    xbox: ['A', 'B', 'X', 'Y', 'LB', 'RB', 'LT', 'RT', 'View', 'Menu', 'L stick', 'R stick', 'D-pad up', 'D-pad down', 'D-pad left', 'D-pad right', 'Xbox'],
    ps: ['Cross', 'Circle', 'Square', 'Triangle', 'L1', 'R1', 'L2', 'R2', 'Share', 'Options', 'L3', 'R3', 'D-pad up', 'D-pad down', 'D-pad left', 'D-pad right', 'PS', 'Touchpad'],
    nin: ['B', 'A', 'Y', 'X', 'L', 'R', 'ZL', 'ZR', '-', '+', 'L stick', 'R stick', 'D-pad up', 'D-pad down', 'D-pad left', 'D-pad right', 'Home']
  };
  const KEYNAMES = { Space: 'Space', ArrowUp: '\u2191', ArrowDown: '\u2193', ArrowLeft: '\u2190', ArrowRight: '\u2192', ShiftLeft: 'L Shift', ShiftRight: 'R Shift', ControlLeft: 'L Ctrl', ControlRight: 'R Ctrl', AltLeft: 'L Alt', AltRight: 'R Alt', Enter: 'Enter', Tab: 'Tab', Backspace: 'Bksp', CapsLock: 'Caps', Semicolon: ';', Quote: "'", Comma: ',', Period: '.', Slash: '/', Backslash: '\\', BracketLeft: '[', BracketRight: ']', Minus: '-', Equal: '=', Backquote: '`', NumpadAdd: 'Num +', NumpadSubtract: 'Num -', NumpadMultiply: 'Num *', NumpadDivide: 'Num /', NumpadDecimal: 'Num .', NumpadEnter: 'Num Enter' };
  const BANNED = /^(Escape|Meta|OS|F\d+|ContextMenu|PrintScreen|Digit[1-9])/;      // Esc always pauses, 1-9 pick fighters and rewards, the rest belongs to the browser
  const copy = o => JSON.parse(JSON.stringify(o)), get = k => { try { return JSON.parse(window.NBSave.get(k, 'null')); } catch (e) { return null; } }, put = (k, v) => window.NBSave.set(k, JSON.stringify(v));
  let keys = copy(KEYS0), pad = copy(PAD0);
  { const k = get('keys'), p = get('pad'); for (const [a] of ACTIONS) { if (k && Array.isArray(k[a])) keys[a] = [0, 1].map(i => typeof k[a][i] === 'string' && !BANNED.test(k[a][i]) ? k[a][i] : null); if (p && a in p) pad[a] = Number.isInteger(p[a]) ? p[a] : null; } }
  { const k = get('keys'), p = get('pad'); if (k && !k.dash && ACTIONS.some(([a]) => a !== 'dash' && keys[a].includes('KeyO'))) keys.dash = [null, null]; if (p && !('dash' in p)) pad.dash = null; }      // saved before there was a dash button (the controller: see below)
  if (keys.block[0] === 'KeyE' && keys.block[1] === 'KeyV' && !Object.keys(keys).some(a => a !== 'block' && keys[a].includes('KeyI'))) keys.block = copy(KEYS0.block);      // (v71: whoever never touched the Block keys gets the new ones)
  const duo = copy(DUO0); for (const s of ['k1', 'k2']) { const k = get(s); if (k) for (const a in DUO0[s]) if (Array.isArray(k[a])) duo[s][a] = [0, 1].map(i => typeof k[a][i] === 'string' && !BANNED.test(k[a][i]) ? k[a][i] : null); }
  // somebody who changed his controls before there was a Block button: it takes whatever is still free
  { const used = c => Object.keys(keys).some(a => a !== 'block' && keys[a].includes(c)); keys.block = keys.block.map((c, i) => c && used(c) ? i ? null : ['KeyI', 'KeyE', 'KeyQ', 'KeyU', 'KeyF', 'KeyV'].find(q => !used(q)) || null : c); }
  if (pad.block != null && Object.keys(pad).some(a => a !== 'block' && pad[a] === pad.block)) { const f = [5, 4, 7, 6].find(i => !Object.keys(pad).some(a => a !== 'block' && pad[a] === i)); pad.block = f == null ? null : f; }
  {      // whoever never changed his controller gets the new buttons; whoever did keeps his, and the dash takes one that is free
    const p = get('pad'), v = p && p.v || 1, was = o => ACTIONS.every(([a]) => a === 'dash' || pad[a] === o[a]);
    if (p && v < PADV) { if (v < 2 && was(PAD80) || was(PAD81)) pad = copy(PAD0); else if (pad.dash == null) { const f = [1, 4, 7, 6, 10, 11].find(i => !Object.keys(pad).some(a => pad[a] === i)); pad.dash = f == null ? null : f; } }
  }
  const putPad = () => put('pad', { ...pad, v: PADV });
  const setOf = s => s && duo[s] || keys;      // 'k1' and 'k2' are the two sides of a shared keyboard, anything else is the normal set
  const label = a => ACTIONS.find(q => q[0] === a)[1];

  // ---- controller state, read once per frame
  const fresh = () => ({ on: false, id: '', kind: 'xbox', ax: 0, az: 0, down: new Set(), hit: new Set(), idx: null });
  const st = fresh();      // whichever controller is being used
  const slots = [fresh(), fresh()], J = { want: 0, stale: new Set() };      // local multiplayer: one controller for each player who uses one. A controller takes the first free place when a button on it is pressed
  const kindOf = id => /054c|playstation|dualshock|dualsense|wireless controller/i.test(id) ? 'ps' : /057e|nintendo|pro controller|joy-con/i.test(id) ? 'nin' : 'xbox';
  const dead = v => Math.abs(v) < .28 ? 0 : (Math.abs(v) - .28) / .72 * Math.sign(v);
  const listPads = () => { try { return [...(navigator.getGamepads ? navigator.getGamepads() : [])].filter(g => g && g.connected !== false); } catch (e) { return []; } };
  const pressed = g => g.buttons.some(b => b.pressed || b.value > .5), busy = g => pressed(g) || g.axes.slice(0, 4).some(v => Math.abs(v) > .6);
  function read(g, st) {
    st.on = true; st.idx = g.index; if (g.id !== st.id) { st.id = g.id; st.kind = kindOf(g.id); }
    const now = new Set(); g.buttons.forEach((b, i) => { if (b.pressed || b.value > .4) now.add(i); }); for (const i of now) if (!st.down.has(i)) st.hit.add(i); st.down = now;
    let x = dead(g.axes[0] || 0), y = dead(g.axes[1] || 0); const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } st.ax = x; st.az = y;
    if (g.mapping !== 'standard' && g.axes.length > 9 && g.axes[9] >= -1.01 && g.axes[9] <= 1.01) { const a = Math.round((g.axes[9] + 1) * 3.5); if (a <= 7) { if ([7, 0, 1].includes(a)) now.add(12); if ([1, 2, 3].includes(a)) now.add(15); if ([3, 4, 5].includes(a)) now.add(13); if ([5, 6, 7].includes(a)) now.add(14); } }      // some older controllers report the d-pad as one axis
    return now.size || l > .3 ? 'used' : '';
  }
  function poll() {
    st.hit = new Set(); const list = listPads(); if (J.want) pollSlots(list);
    if (!list.length) { const lost = st.on; st.on = false; st.down = new Set(); st.ax = st.az = 0; st.idx = null; return lost ? 'lost' : ''; }
    return read(list.find(q => q.index === st.idx && !list.some(o => o !== q && busy(o) && !busy(q))) || list.find(busy) || list[0], st);
  }
  function pollSlots(list) {      // s.joined / s.lost are true for the one frame in which it happens
    for (const i of [...J.stale]) { const g = list.find(q => q.index === i); if (!g || !pressed(g)) J.stale.delete(i); }
    slots.forEach((s, n) => {
      s.hit = new Set(); s.joined = s.lost = false; if (n >= J.want) return; const g = s.idx != null && list.find(q => q.index === s.idx);
      if (g) { s.joined = !s.on; read(g, s); return; }
      if (s.on) { s.on = false; s.lost = true; s.down = new Set(); s.ax = s.az = 0; }
      const f = list.find(q => pressed(q) && !J.stale.has(q.index) && !slots.some((o, m) => m < J.want && o !== s && o.idx === q.index)); if (f) { read(f, s); s.hit = new Set(); s.joined = true; }
    });
  }
  // forget who had which controller and wait for `n` of them. One whose button is still down has to let go first
  function join(n) { J.want = n; J.stale = new Set(listPads().filter(pressed).map(g => g.index)); slots.forEach(s => Object.assign(s, fresh(), { joined: false, lost: false })); }

  window.NBInput = {
    ACTIONS, DUO: Object.keys(DUO0.k1), label, state: st, slots, poll, join, setOf,
    get keys() { return keys; }, get pad() { return pad; },
    actionOf(code, set) { const k = setOf(set); for (const [a] of ACTIONS) if (k[a] && k[a].includes(code)) return a; return null; },
    held(down, a, set) { const k = setOf(set)[a]; return !!k && k.some(c => c && down[c]); },
    padHeld(a, s) { return pad[a] != null && (s || st).down.has(pad[a]); }, padHit(a, s) { return pad[a] != null && (s || st).hit.has(pad[a]); },
    keyName(c) { return !c ? '\u2013' : KEYNAMES[c] || c.replace(/^Key|^Digit/, '').replace(/^Numpad/, 'Num '); },
    padName(i, s) { return i == null ? '\u2013' : NAMES[(s || st).kind][i] || 'Button ' + (i + 1); },
    // the name to show in tips and on the HUD for an action
    show(a, dev, who) { const k = setOf(who && who.set)[a] || keys[a]; return dev === 'pad' ? this.padName(pad[a], who && slots[who.slot]) : this.keyName(k[0] || k[1]); },      // who = { set } or { slot } in local multiplayer
    /* give a key to an action. A key that already belonged to something else changes places with the old one, so nothing is bound twice. Returns a sentence for the player */
    setKey(a, slot, code, set) {
      const keys = setOf(set), other = set && duo[set === 'k1' ? 'k2' : 'k1'], taken = other && Object.keys(other).find(b => other[b].includes(code)); if (taken) return { ok: false, msg: this.keyName(code) + ' is the other player\u2019s ' + label(taken) + ' key' };
      if (BANNED.test(code)) return { ok: false, msg: this.keyName(code) + ' can\u2019t be used here' };
      const old = keys[a][slot]; if (old === code) return { ok: true, msg: '' };
      let msg = label(a) + ' is now ' + this.keyName(code);
      for (const [b] of ACTIONS) { const i = keys[b] ? keys[b].indexOf(code) : -1; if (i < 0) continue; if (b === a) { keys[a][i] = old; continue; } keys[b][i] = old; msg += '. ' + label(b) + (keys[b].some(Boolean) ? ' now uses ' + keys[b].filter(Boolean).map(c => this.keyName(c)).join(' or ') : ' has no key now'); }
      keys[a][slot] = code; put(set || 'keys', keys); return { ok: true, msg };
    },
    setPad(a, i) {
      const old = pad[a]; if (old === i) return { ok: true, msg: '' }; let msg = label(a) + ' is now ' + this.padName(i);
      for (const [b] of ACTIONS) if (b !== a && pad[b] === i) { pad[b] = old; msg += '. ' + label(b) + (old == null ? ' has no button now' : ' now uses ' + this.padName(old)); }
      pad[a] = i; putPad(); return { ok: true, msg };
    },
    reset(which) { if (duo[which]) { duo[which] = copy(DUO0[which]); put(which, duo[which]); } else if (which === 'pad') { pad = copy(PAD0); putPad(); } else { keys = copy(KEYS0); put('keys', keys); } }
  };
})();
