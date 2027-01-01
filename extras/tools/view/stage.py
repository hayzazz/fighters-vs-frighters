"""One background as the game shows it (numbers: tools/r3d/stages.py, stage1 to stage14).   python3 extras/tools/view/stage.py 12 out.png"""
import json, os, sys; from PIL import Image
n=int(sys.argv[1]); D=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'art', 'stages', ''); o=lambda k: Image.open(D+k+'.png').convert('RGBA')
P=json.load(open(D+'props_%d.json'%n)); S=Image.new('RGBA',(960,540),(0,0,0,255))
def pr(layer,dx=0):
    for p in P:
        if p['layer'] not in layer or p.get('fly') or p.get('fall') or p.get('blow'): continue
        im=o(p['s']); c=p.get('cols') or p['n']; i=min(1,p['n']-1) if p.get('blink') is None else p['n']-1; f=im.crop((i%c*p['w'],i//c*p['h'],(i%c+1)*p['w'],(i//c+1)*p['h']))
        for x,y,ph in p['at']:
            x-=dx
            t=Image.new('RGBA',S.size); t.paste(f,(int(x-p['ax']),int(y-p['ay']))); S.alpha_composite(t)
dx=int(sys.argv[3]) if len(sys.argv)>3 else 0
S.alpha_composite(o('bg_far_%d'%n)); pr(('far','sky'),dx); S.alpha_composite(o('bg_back_%d'%n)); pr(('back','behind'),dx); S.alpha_composite(o('bg_mid_%d'%n)); pr(('mid',),dx); S.alpha_composite(o('bg_ground_%d'%n),(0,300)); pr(('ground','floor'),dx); S.convert('RGB').save(sys.argv[2])
