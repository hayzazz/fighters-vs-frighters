/* FIGHTERS VS FRIGHTERS - notes while playing. In developer mode (cheat code DEV) F2 stops the game and opens a small box: write what is wrong, and the picture and everything that was going on is kept with it.
   "Download notes" makes one file, notes-<date>.html: open it in a browser to read it, or give it to whoever works on the game (tools/notes.py takes it apart into notes.md and pictures).
   Nothing is sent anywhere: the notes stay in this browser until they are deleted. */
(function () {
'use strict';
const KEY = 'fvf_notes', B = window.BALANCE, $ = id => document.getElementById(id), safe = (f, d) => { try { return f(); } catch (e) { return d; } };
let box = null, now = null, paused = false, list = safe(() => JSON.parse(localStorage.getItem(KEY)), null) || [];
const keep = () => safe(() => { localStorage.setItem(KEY, JSON.stringify(list)); return true; }, false), G = () => window.NB.G, esc = t => String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
function picture() { const c = $('game'), s = document.createElement('canvas'); s.width = 960; s.height = Math.round(960 * c.height / c.width); return safe(() => { window.NB.render(); s.getContext('2d').drawImage(c, 0, 0, s.width, s.height); return s.toDataURL('image/jpeg', .72); }, null); }      // (a game opened by double-clicking index.html may not read its own picture back: browsers forbid it)
function facts() {      // what was going on, in plain words and numbers
  const N = window.NB, g = G(), fight = N.players.length > 0, perk = id => (B.perks.major.find(q => q.id === id) || {}).name || id, up = id => (B.perks.minor.find(q => q.id === id) || {}).name || id, r = v => Math.round(v), o = { version: window.GAME_VERSION, when: new Date().toString().slice(0, 24), where: g.state === 'title' ? 'menu: ' + g.screen : g.state, window: innerWidth + ' x ' + innerHeight, browser: navigator.userAgent };
  const trip = window.NBSave.get('trip', ''); if (trip) o.lastError = trip;      // the last thing that went wrong (tripped in js/game.js)
  if (g.screen === 'book' && g.state === 'title') o.compendiumPage = N.BOOK.p; if (!fight) return o;
  Object.assign(o, { mode: g.vs ? g.vs.meet ? 'campaign, duel on the road' : 'versus' : g.test ? 'practice' : 'campaign', difficulty: g.diff, stage: (B.stages[N.stageIdx] || {}).name, stageNumber: g.depth + 1, wave: N.round + 1, seconds: r(g.clock) }); if (g.meet) o.encounter = g.meet.kind; if (N.NET.play) o.online = true;
  o.fighters = N.players.map(p => ({ name: B.players[p.id].name, look: p.skin ? 'variant' : 'normal', health: r(p.hp) + ' / ' + r(p.maxHp), energy: r(p.power), doing: p.act ? p.act.mv || p.act.type : p.state, x: r(p.x - N.cam.x), depth: r(p.z), height: r(p.y), facing: p.face > 0 ? 'right' : 'left', perks: [...p.perks].map(perk), ownPerk: p.uniq || 0, ownPerk2: p.uniq2 || 0, ownPerk3: p.uniq3 || 0, statUpgrades: Object.entries(p.minors).map(([k, n]) => up(k) + ' x' + n) }));
  o.frighters = N.enemies.filter(e => !e.dead).slice(0, 14).map(e => ({ name: (window.LORE.frighters[e.type] || {}).name || e.type, type: e.type, doing: e.mo && e.mo.k || e.cur && e.cur.type || e.state, picture: safe(() => { const f = N.enemyFrame(e); return f[0] + ' ' + Math.floor(f[1]); }, ''), health: r(e.hp / e.maxHp * 100) + '%', x: r(e.x - N.cam.x), depth: r(e.z) })); return o;
}
function build() {
  box = document.createElement('div'); box.id = 'notes'; box.style.cssText = 'position:absolute;inset:0;z-index:40;display:none;align-items:center;justify-content:center;background:rgba(4,2,8,.72)';
  box.innerHTML = '<div style="width:62%;max-height:94%;overflow:auto;padding:calc(1.6*var(--u));background:#130c18;border:calc(.3*var(--u)) solid #6b4a58;text-align:left;color:var(--bone);font-size:calc(1.6*var(--u))"><b style="font-size:calc(2.2*var(--u))">What is wrong here?</b><img id="ntPic" style="display:block;width:46%;margin:calc(.8*var(--u)) 0" alt=""><p id="ntNo" style="margin:.4em 0;color:#e0a13a"></p><textarea id="ntText" rows="3" style="box-sizing:border-box;width:100%;font:inherit;color:var(--bone);background:#0b0810;border:calc(.2*var(--u)) solid #6b4a58;padding:.5em;user-select:text;-webkit-user-select:text"></textarea><p style="display:flex;gap:calc(1*var(--u));margin:calc(.8*var(--u)) 0"><button class="btn" id="ntSave">Save note</button><button class="btn sec" id="ntBack">Back to the game</button></p><p id="ntHow" style="margin:0;color:#b9aa8c"></p><p style="display:flex;gap:calc(1*var(--u));margin:calc(.6*var(--u)) 0 0"><button class="btn sec" id="ntFile">Download notes</button><button class="btn sec" id="ntWipe">Delete all notes</button></p></div>';
  $('stage').appendChild(box); $('ntSave').addEventListener('click', save); $('ntBack').addEventListener('click', close); $('ntFile').addEventListener('click', file); $('ntWipe').addEventListener('click', wipe);
}
function count() { const n = list.length; $('ntHow').textContent = n ? n + (n === 1 ? ' note' : ' notes') + ' saved so far.' : 'No notes saved yet.'; $('ntFile').disabled = $('ntWipe').disabled = !n; $('ntWipe').textContent = 'Delete all notes'; }
function open() {
  if (!box) build(); now = Object.assign({ text: '' }, { shot: picture() }, facts()); paused = !G().paused && ['intro', 'fight', 'advance', 'entrance', 'dying'].includes(G().state) && !window.NB.NET.play; if (paused) window.NB.setPaused(true);
  $('ntPic').style.display = now.shot ? 'block' : 'none'; if (now.shot) $('ntPic').src = now.shot; $('ntNo').textContent = now.shot ? '' : 'No picture this time: the browser only allows it when the game runs from a web address. Everything else is kept.'; $('ntText').value = ''; count(); box.style.display = 'flex'; setTimeout(() => $('ntText').focus(), 30);
}
function close() { box.style.display = 'none'; now = null; if (paused) window.NB.setPaused(false); paused = false; }
function save() {
  const t = $('ntText').value.trim(); if (!t) { $('ntText').focus(); return; } now.text = t; list.push(now); if (!keep()) { list.pop(); $('ntHow').textContent = 'The store for notes is full. Download the notes, delete them, then save this one again.'; return; } close();
}
function wipe() { const b = $('ntWipe'); if (b.textContent !== 'Really delete them?') { b.textContent = 'Really delete them?'; return; } list = []; keep(); count(); }
function file() {
  const line = (k, v) => v == null || v === '' || Array.isArray(v) && !v.length ? '' : `<li><b>${esc(k)}</b>: ${esc(typeof v === 'object' ? JSON.stringify(v) : v)}</li>`, d = new Date(), p = v => String(v).padStart(2, '0'), name = `notes-${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}-${p(d.getHours())}${p(d.getMinutes())}.html`;
  const html = '<!DOCTYPE html><meta charset="utf-8"><title>Notes on Fighters vs Frighters</title><style>body{font:16px/1.45 sans-serif;max-width:980px;margin:24px auto;padding:0 16px}img{max-width:100%}li{font-size:13px;color:#555;overflow-wrap:anywhere}h2{margin-top:44px}</style><h1>Notes on Fighters vs Frighters</h1>' + list.map((n, i) => `<h2>${i + 1}. ${esc(n.text).replace(/\n/g, '<br>')}</h2>${n.shot ? `<img src="${n.shot}" alt="">` : ''}<ul>${Object.entries(n).filter(([k]) => k !== 'text' && k !== 'shot').map(([k, v]) => line(k, v)).join('')}</ul>`).join('') + `<script type="application/json" id="data">${JSON.stringify(list).replace(/</g, '\\u003c')}</` + 'script>';
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([html], { type: 'text/html' })); a.download = name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000);
}
addEventListener('keydown', e => {      // (in the capture phase, so that nothing that is typed here reaches the game)
  const isOpen = box && box.style.display !== 'none'; if (isOpen) { e.stopImmediatePropagation(); if (e.key === 'Escape' || e.key === 'F2') { e.preventDefault(); close(); } else if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) save(); return; }
  if (e.key === 'F2' && window.NB && G().dev) { e.preventDefault(); e.stopImmediatePropagation(); open(); }
}, true);
window.NBNotes = { open, facts, get list() { return list; } };
})();
