"""Builds release/ (what goes online) and starts it on a computer and on a phone. Must say ok twice.   python3 extras/tests/build.py"""
import os, subprocess, sys
from common import P, ROOT
for t in ('pack.py', 'release.py'): subprocess.run([sys.executable, os.path.join(ROOT, 'extras', 'tools', t)], check=True)
bad = 0
with P() as p:
    b = p.chromium.launch()
    for vp, t in ((dict(width=1280, height=720), False), (dict(width=390, height=844), True)):
        g = b.new_context(viewport=vp, has_touch=t, is_mobile=t).new_page(); er = []; g.on('pageerror', lambda e: er.append(str(e))); g.goto('file:///' + os.path.join(ROOT, 'extras', 'release', 'index.html').replace(os.sep, '/').lstrip('/')); g.wait_for_function("()=>document.getElementById('loading').classList.contains('ready')", timeout=60000); g.keyboard.press('ArrowUp'); g.wait_for_function("()=>document.getElementById('loading').classList.contains('hidden')"); g.wait_for_timeout(300)
        g.evaluate("()=>{NB.startRun('jane');NB.setDev(true)}"); g.wait_for_timeout(1500); g.locator('.spot.go').first.click(); g.wait_for_timeout(8000); s = g.evaluate("()=>NB.G.state"); good = s == 'fight' and not er; bad += not good; print('ok  ' if good else 'FAIL', 'phone' if t else 'computer', s, er[:2])
    b.close()
raise SystemExit(bad)
