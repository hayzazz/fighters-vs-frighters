"""Pictures from the finished sprite sheets (art/) in a grid.
    python3 extras/tools/view/sprites.py out.png zoom columns folder:name:row:frames ...     folder: f = fighters, e = enemies, x = effects; frames: 0,1,2 or *
    python3 extras/tools/view/sprites.py /tmp/a.png 3 5 e:baron:charge:* f:john:melee:0,3"""
import os, sys; ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools')); import sheets; from PIL import Image, ImageDraw
z=int(sys.argv[2]); C=int(sys.argv[3]); L=[]
for a in sys.argv[4:]:
    d,n,r,fr=a.split(':'); m,F=sheets.load({'f':'fighters','e':'enemies','x':'effects'}[d],n); r=r if r in F else list(F)[0]
    for i in (range(len(F[r])) if fr=='*' else [int(k) for k in fr.split(',')]): f=F[r][min(i,len(F[r])-1)].convert('RGBA'); L.append((n,f.crop(f.getbbox() or (0,0,2,2))))
w=max(f.width for _,f in L)*z+6; h=max(f.height for _,f in L)*z+16; R=(len(L)+C-1)//C; S=Image.new('RGB',(w*C,h*R),(92,88,104)); D=ImageDraw.Draw(S)
for k,(n,f) in enumerate(L): j=f.resize((f.width*z,f.height*z),0); S.paste(j,(k%C*w+3,k//C*h+h-j.height-2),j); D.text((k%C*w+3,k//C*h),n,fill=(255,255,200))
S.save(sys.argv[1]); print(S.size)
