/* FIGHTERS VS FRIGHTERS - the line between two players who play online. window.NBNet
   The two computers talk to each other directly (WebRTC). They only need somebody to introduce them: a free public service (PeerJS, js/vendor/) that knows for a moment which code belongs to which computer. As soon as they have found each other it is out of the picture.
     open(code, ev)   code = null: host a game and wait. Otherwise: join the game with this code. ev = what to call:
                      code(c) the host's code is ready, up() the two are connected, msg(o) something has arrived, fast(bytes) the same for button presses, down(text) the other one is gone, fail(text) it did not work
     send(o)          a message that is sure to arrive, in order          fast(bytes)   one that is quick, but may get lost
     close()          hang up
   What the messages mean is the game's business (js/game.js, ONLINE). For Steam, write another file with the same few functions around Steam's lobbies and leave the rest alone. */
(function () {
'use strict';
const VERSION = 'fof-76', LIB = 'js/vendor/peerjs.min.js', PREFIX = 'fightorfright-', ABC = 'ABCDEFGHJKMNPQRSTUVWXYZ', LEN = 6, QUIET = 12000;      // VERSION: both players need the same game. Raise it whenever anything changes that a match depends on. ABC: no I, L, O. QUIET = ms without a sign of life before the other one counts as gone
const T = { lib: 'The online part of the game could not be loaded. Check your internet connection and try again.', service: 'The service that connects players cannot be reached. Check your internet connection and try again in a moment.', none: 'There is no game with this code. Ask for the code again: it only works while the host is waiting.', old: 'This browser cannot play online.', wall: 'The two computers cannot reach each other. One of the two networks may be blocking it.', left: 'The other player has left.', lost: 'The connection to the other player is gone.' };
let peer = null, conn = null, quick = null, ev = null, beat = 0, wait = 0, seen = 0, rtt = 0, up = false, turn = 0;
const newCode = () => { const r = new Uint32Array(LEN); crypto.getRandomValues(r); return [...r].map(v => ABC[v % ABC.length]).join(''); };
const clean = c => String(c || '').toUpperCase().replace(/[^A-Z]/g, '');
function lib() { return window.Peer ? Promise.resolve() : new Promise((ok, no) => { const s = document.createElement('script'); s.src = LIB; s.onload = () => window.Peer ? ok() : no(); s.onerror = () => { s.remove(); no(); }; document.head.appendChild(s); }); }
function close() {
  turn++; clearInterval(beat); clearTimeout(wait); const c = conn, p = peer, q = quick; up = false; conn = peer = quick = ev = null; rtt = 0; if (q) q.onmessage = null;
  if (c && c.open) { try { c.send({ t: 'bye' }); } catch (e) { /* already gone */ } } setTimeout(() => { try { if (c) c.close(); if (p) p.destroy(); } catch (e) { /* already gone */ } }, 150);
}
function fail(text) { const e = ev; close(); if (e) e.fail(text); }
function down(text) { const e = ev; close(); if (e) e.down(text); }
function open(code, on) {
  close(); ev = on; const me = turn, host = !code, stale = () => me !== turn; if (!window.RTCPeerConnection) { fail(T.old); return; }
  lib().then(() => { if (!stale()) start(host ? newCode() : clean(code), host, stale); }, () => { if (!stale()) fail(T.lib); });
}
function start(code, host, stale) {
  const opt = Object.assign({ debug: 0 }, window.FOF_PEER), p = peer = host ? new window.Peer(PREFIX + code, opt) : new window.Peer(opt);
  clearTimeout(wait); wait = setTimeout(() => { if (!stale() && p === peer && !p.open) fail(T.service); }, 15000);      // the service does not answer at all
  p.on('open', () => {
    if (stale() || p !== peer) return; clearTimeout(wait); if (host) { ev.code(code); return; }
    hook(p.connect(PREFIX + code, { reliable: true, serialization: 'json' }), stale); wait = setTimeout(() => { if (!stale() && !up) fail(T.wall); }, 25000);
  });
  p.on('connection', c => { if (stale() || !host || conn) { c.on('open', () => c.close()); return; } hook(c, stale); });
  p.on('error', e => {
    if (stale() || up || p !== peer) return; if (e.type === 'unavailable-id') { peer = null; p.destroy(); start(newCode(), host, stale); return; }      // somebody else has this code: take another
    if (host && conn && ['webrtc', 'peer-unavailable'].includes(e.type)) { conn = null; return; } fail(e.type === 'peer-unavailable' ? T.none : e.type === 'browser-incompatible' ? T.old : e.type === 'webrtc' ? T.wall : T.service);
  });
  p.on('disconnected', () => { if (!stale() && !up && p === peer && !p.destroyed) { try { p.reconnect(); } catch (e) { fail(T.service); } } });
}
function hook(c, stale) {
  conn = c; const mine = () => !stale() && conn === c;
  c.on('open', () => {
    if (!mine()) return; try { quick = c.peerConnection.createDataChannel('quick', { negotiated: true, id: 101, ordered: false, maxRetransmits: 0 }); quick.binaryType = 'arraybuffer'; quick.onmessage = m => { seen = performance.now(); if (mine() && up) ev.fast(new Uint8Array(m.data)); }; } catch (e) { quick = null; }
    seen = performance.now(); c.send({ t: 'hello', v: VERSION }); beat = setInterval(() => { if (!mine()) return; const n = performance.now(); if (n - seen > QUIET) { down(T.lost); return; } if (c.open) c.send({ t: '~', a: n }); }, 1000);
  });
  c.on('data', o => {
    if (!mine() || !o || typeof o !== 'object') return; seen = performance.now();
    if (o.t === '~') { c.send({ t: '~~', a: o.a }); return; } if (o.t === '~~') { const v = seen - o.a; rtt = rtt ? rtt * .8 + v * .2 : v; return; } if (o.t === 'bye') { (up ? down : fail)(T.left); return; }
    if (o.t === 'hello') { if (o.v !== VERSION) { fail('You two have different versions of the game. Both need the newest one: reload the page or update.'); return; } if (up) return; up = true; clearTimeout(wait); c.send({ t: '~', a: seen }); ev.up(); setTimeout(() => { if (mine() && peer && !peer.disconnected) peer.disconnect(); }, 3000); return; }      // the code is not needed any more, and nobody else can use it
    if (o.t === 'q') { if (up) ev.fast(Uint8Array.from(o.d)); return; } if (up) ev.msg(o);
  });
  c.on('close', () => { if (mine()) { if (up) down(T.left); else if (peer && !peer.destroyed && ev.code) conn = null; } });
  c.on('error', () => { if (mine() && !up) { conn = null; } });
}
if (window.addEventListener) addEventListener('pagehide', () => { if (up) close(); });
window.NBNet = {
  VERSION, LEN, clean, open, close, get up() { return up; }, get rtt() { return rtt; },
  send(o) { if (conn && conn.open) { try { conn.send(o); } catch (e) { /* he will be missed soon enough */ } } },
  fast(b) { if (quick && quick.readyState === 'open') { try { quick.send(b); } catch (e) { /* the next one repeats it */ } } else if (conn && conn.open) conn.send({ t: 'q', d: Array.from(b) }); }
};
})();
