"""Writes the position of both hands in every frame into the fighters' master sheets (art/fighters/*.json) without drawing anything: python3 hands.py [names...], then tools/pack.py. build3d.py does the same for every sheet it renders."""
import json, os, sys
import build3d as B
if __name__ == '__main__':
    for n in sys.argv[1:] or B.HEROES: p = os.path.join(B.sheets.ART, 'fighters', n + '.json'); m = json.load(open(p)); m['hands'] = B.hands(n, m['rows']); json.dump(m, open(p, 'w')); print(n)
