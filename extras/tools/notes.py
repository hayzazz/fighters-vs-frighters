"""Takes a notes file from the game (F2 in developer mode, "Download notes") apart into text and pictures.
    python3 extras/tools/notes.py notes-2026-12-28-1130.html      -> notes/2026-12-28-1130/notes.md, 01.jpg, 02.jpg ..."""
import base64, html, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for f in sys.argv[1:]:
    t = open(f, encoding='utf8').read(); L = json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>', t, re.S)[1]); d = os.path.join(ROOT, 'notes', re.sub(r'^notes-|\.html$', '', os.path.basename(f))); os.makedirs(d, exist_ok=True); o = ['# Notes from %s' % os.path.basename(f), '']
    for i, n in enumerate(L, 1):
        o += ['## %d. %s' % (i, n['text'].replace('\n', ' ')), '']; s = n.get('shot')
        if s: open(os.path.join(d, '%02d.jpg' % i), 'wb').write(base64.b64decode(s.split(',', 1)[1])); o += ['Picture: %02d.jpg' % i, '']
        for k, v in n.items():
            if k in ('text', 'shot', 'browser') or v in ('', None, []): continue
            o += ['- %s: %s' % (k, '; '.join(json.dumps(q, ensure_ascii=False) if isinstance(q, dict) else str(q) for q in v) if isinstance(v, list) else v)]
        o += ['', '- [ ] done', '']
    open(os.path.join(d, 'notes.md'), 'w', encoding='utf8').write('\n'.join(o)); print(len(L), 'notes ->', os.path.join(d, 'notes.md'))
