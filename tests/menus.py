"""Clicks through the menus, the Compendium and a campaign that is abandoned, and checks what the save file makes of it.   python3 tests/menus.py"""
from common import *
def ok(name, v): print('ok  ' if v else 'FAIL', name); FAILS.extend([] if v else [name])
FAILS = []
with P() as p:
    b, g, er = start(p); at = lambda: g.evaluate("()=>NB.G.screen"); click = lambda s, t=250: (g.click(s), g.wait_for_timeout(t))
    click('#tMulti'); ok('Multiplayer', at() == 'multi'); click('#tDuo'); ok('Local', at() == 'mode'); g.keyboard.press('Escape'); g.wait_for_timeout(150); click('#tNet'); ok('Online', at() == 'online'); g.keyboard.press('Escape'); g.keyboard.press('Escape'); g.wait_for_timeout(150); ok('back to the title', at() == 'title')
    click('#tOptions'); ok('Options', at() == 'options'); click('#opBack'); click('#tBook', 2600); ok('the book opens', g.is_visible('[data-go=frighters]')); click('[data-go=frighters]', 1900); ok('Frighters chapter', g.evaluate("()=>NB.BOOK.p") == 13); g.keyboard.press('ArrowRight'); g.wait_for_timeout(1000); ok('a page is turned', g.evaluate("()=>NB.BOOK.p") == 14); click('#bkBack')
    click('#tPlay'); click('#mdCamp'); click('#select .card[data-id=john]', 1500); click('.spot.go', 9000); g.evaluate("()=>{NB.P.maxHp=NB.P.hp=1e6}"); g.wait_for_timeout(4000); g.evaluate("()=>{for(const e of NB.enemies.slice(0,2))NB.hurtEnemy(e,9999,{})}"); g.wait_for_timeout(500); g.keyboard.press('Escape'); g.wait_for_timeout(300); g.click('#pmMenu'); g.wait_for_timeout(200)
    if g.is_visible('#pmMenu'): g.click('#pmMenu')
    g.wait_for_timeout(300); r, k = g.evaluate("()=>[NBSave.runs('john'),NBSave.book.kills]"); ok('an abandoned campaign counts', r['played'] == 1 and sum(k.values()) >= 2); ok('no errors on the page', not er); print(er[:3]); b.close()
raise SystemExit(1 if FAILS else 0)
