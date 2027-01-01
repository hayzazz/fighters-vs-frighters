import os, sys; T_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(T_, 'r3d'), T_]      # models of the game from other sides, for the capsules
import core,cast,hd,finish,moves,build3d as B
from PIL import Image
def view(y,p): core.Scene.__init__.__defaults__=(1.0,y,p)
def hum(name,anim,i,n,y,p,**up):
    view(y,p); st=B.style_for(name,anim,i); q=dict(moves.get(st,anim,i,n)); q.update(up); b=cast.humanoid(st,q); finish.surfaces(b.s,b.m.l,name,1.0); im=hd.pixels(b.s,b.m.l,260,240,130,190); view(38,9); return im
def cre(name,anim,i,n,y,p):
    import creatures; view(y,p); sc,m,size,ss=creatures.ALL[name](anim,i,n); finish.surfaces(sc,m,name,1.0); im=hd.pixels(sc,m,*size); view(38,9); return im
def sheet(L,out,k=3,c=5):
    L=[f.crop(f.getbbox()) for f in L]; w=max(f.width for f in L)*k+8; h=max(f.height for f in L)*k+8; S=Image.new('RGBA',(w*c,h*((len(L)+c-1)//c)),(90,84,100,255))
    for i,f in enumerate(L): f=f.resize((f.width*k,f.height*k),0); S.alpha_composite(f,(i%c*w,i//c*h+h-f.height))
    S.save(out)
if __name__=='__main__':
    L=[]
    for y,p in ((38,9),(60,-10),(75,-18),(88,-25)): L.append(hum('john','stand',0,6,y,p))
    L.append(hum('john','stand',0,6,75,-18,nod=16))
    for y,p in ((60,-10),(75,-18),(88,-25)): L.append(hum('jane','stand',0,6,y,p))
    L.append(hum('jane','range',0,6,75,-18,nod=16))
    L.append(hum('john','block',1,4,75,-15,nod=16))
    for y,p in ((38,30),(-60,30),(-120,25),(60,40)): L.append(hum('zombie','walk',2,8,y,p,nod=-22))
    for y,p in ((38,30),(-60,30),(60,40)): L.append(hum('werewolf','swing',1,6,y,p,nod=-22))
    sheet(L,'/tmp/a.png',2,6)
