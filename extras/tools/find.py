"""grep for files with very long lines: only the text round every hit.   python3 extras/tools/find.py js/game.js "function killEnemy" [chars before] [chars after] [most hits]"""
import os, re, sys
f,pat=sys.argv[1],sys.argv[2]; a=int(sys.argv[3]) if len(sys.argv)>3 else 150; b=int(sys.argv[4]) if len(sys.argv)>4 else 250; m=int(sys.argv[5]) if len(sys.argv)>5 else 40
for f in f.split(','):
    last=-1
    for i,l in enumerate(open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), f), encoding='utf8'),1):
        e=-1
        for q in re.finditer(pat,l):
            if q.start()<e: continue
            e=q.end()+b; print(f"{f.split('/')[-1]}:{i}: {l[max(0,q.start()-a):q.end()+b].strip()}\n"); m-=1
            if m<=0: sys.exit()
