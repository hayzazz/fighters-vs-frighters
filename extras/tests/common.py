"""What the tests share: a small web server for this folder and a browser page in which the clock only moves when a test says so.   Needs: pip install playwright && playwright install chromium"""
import functools, http.server, os, threading
from playwright.sync_api import sync_playwright as P
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))      # the game's folder
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
SRV = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT)); threading.Thread(target=SRV.serve_forever, daemon=True).start(); URL = 'http://127.0.0.1:%d/index.html' % SRV.server_port
def start(p, w=1280, h=720, **k):      # the game as a player sees it, in the main menu
    b = p.chromium.launch(); c = b.new_context(viewport=dict(width=w, height=h), **k); g = c.new_page(); er = []; g.on('pageerror', lambda e: er.append(str(e) + (e.stack or '')[:300])); g.goto(URL); g.wait_for_function("()=>document.getElementById('loading').classList.contains('ready')", timeout=60000); g.keyboard.press('ArrowUp'); g.wait_for_function("()=>document.getElementById('loading').classList.contains('hidden')"); g.wait_for_timeout(300); return b, g, er
def page(p):      # by hand: go(n) = n steps of 1/60 s, key(code, down), till(state). window.NB is the inside of the game (end of js/game.js)
    b, g, er = start(p, 960, 540); g.evaluate("()=>{window.requestAnimationFrame=()=>0;for(const k of ['startRun','startDuo']){const f=NB[k];NB[k]=(...a)=>{const r=f(...a);if(NB.G.state==='map'){NB.G.t=1;NB.choosePlace(0);let n=0;while(NB.G.state==='map'&&n++<300)NB.update(1/60)}return r}}window.go=n=>{for(let i=0;i<n;i++)NB.update(1/60)};window.till=(s,m=2000)=>{let k=0;while(NB.G.state!==s&&k++<m)NB.update(1/60)};window.key=(c,v)=>dispatchEvent(new KeyboardEvent(v?'keydown':'keyup',{code:c,bubbles:true}));NBArt.get(Object.keys(ATLAS))}")
    for _ in range(200):
        if g.evaluate("()=>NBArt.ready(Object.keys(ATLAS))"): break
        g.wait_for_timeout(200)
    return b, g, er
