"""Steam pictures and the loading picture, made from the sprites of the game. Writes promo/.   python3 extras/tools/promo/capsules.py [main library_hero ...]"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [HERE, os.path.join(ROOT, 'tools')]
import sheets, numpy as np, random, math, cv2
from PIL import Image, ImageFilter
LOGO=Image.open(os.path.join(HERE, 'source', 'logo.png')).convert('RGBA')
C={}
def spr(d,n,r,i):
    if (d,n) not in C: C[d,n]=sheets.load(d,n)[1]
    f=C[d,n][r][i].convert('RGBA'); return f.crop(f.getbbox())
def sh(m,dx,dy): return np.roll(np.roll(m,dy,0),dx,1)
def wrap(im,k,flip,rim,dark): SRC['x']=im; return fig('x',None,None,None,k,flip,rim,dark)
SRC={}
def fig(d,n,r,i,k,flip=False,rim=None,dark=0,tint=(18,8,34)):
    f=SRC['x'].crop(SRC['x'].getbbox()) if d=='x' else spr(d,n,r,i); f=f.transpose(0) if flip else f; p=Image.new('RGBA',(f.width+4,f.height+4)); p.paste(f,(2,2)); a=np.array(p).astype(float); m=a[...,3]>200
    e=m&sh(m,1,0)&sh(m,-1,0)&sh(m,0,1)&sh(m,0,-1)
    if dark: a[m,:3]=a[m,:3]*(1-dark)+np.array(tint)*dark
    if rim:
        s,col,am=rim; q=e&~sh(e,-s,0)|e&~sh(e,-s,1)&~sh(e,0,1); a[q,:3]=a[q,:3]*(1-am)+np.array(col)*am
    return Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA').resize((p.width*k,p.height*k),0)
def glow(im,x,y,rx,ry,col,am,steps=14):
    W,H=im.size; Y,X=np.mgrid[0:H,0:W]; X=X//3*3; Y=Y//3*3; g=np.clip(1-np.hypot((X-x)/rx,(Y-y)/ry),0,1)**1.5; g=np.floor(g*steps)/steps*am; a=np.array(im.convert('RGB')).astype(float); a=255-(255-a)*(1-g[...,None]*np.array(col)/255); return Image.fromarray(a.astype(np.uint8)).convert('RGBA')
def dim(im,f): a=np.array(im).astype(float); a[...,:3]*=f[...,None]; return Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA')
def back(W,H,name,k,cx,hor,b=.62,col=(1,.86,1.12)):
    s=Image.open(os.path.join(HERE, 'source', name + '.png')).convert('RGBA'); s=s.resize((960*k,540*k),0); x=cx*k-W//2; y=338*k-hor; c=Image.new('RGBA',(W,H),tuple(s.getpixel((5,5)))); c.paste(s,(-x,-y)); a=np.array(c).astype(float); a[...,:3]*=np.array(col)*b; 
    Y=np.mgrid[0:H,0:W][0]//4*4; return Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA')
def moon(im,x,y,r,k=4,col=((255,226,190),(240,178,130),(206,120,96))):
    im=glow(im,x,y,r*2.6,r*2.6,(255,110,70),.5); R=r//k; n=2*R+1; Y,X=np.mgrid[-R:R+1,-R:R+1]; d=np.hypot(X,Y); a=np.zeros((n,n,4),np.uint8); lit=(X*-.5+Y*-.6)/R; rnd=random.Random(4)
    a[...,:3]=np.where((lit>-.1)[...,None],col[0],np.where((lit>-.5)[...,None],col[1],col[2]))
    for _ in range(11):
        cx,cy,cr=rnd.uniform(-.75,.75)*R,rnd.uniform(-.75,.75)*R,rnd.uniform(.06,.2)*R; q=np.hypot(X-cx,Y-cy)<cr; a[q,:3]=np.where((lit>-.1)[...,None],col[1],col[2])[q]
    a[...,3]=(d<=R)*255; m=Image.fromarray(a,'RGBA').resize((n*k,n*k),0); im.alpha_composite(m,(0,0)) if False else None; l=Image.new('RGBA',im.size); l.paste(m,(int(x-m.width/2),int(y-m.height/2))); im.alpha_composite(l); return im
def put(im,f,x,y,halo=None):      # x = middle, y = bottom
    l=Image.new('RGBA',im.size); l.paste(f,(int(x-f.width/2),int(y-f.height)))
    if halo:
        a=np.array(l)[...,3]; g=cv2.GaussianBlur(a.astype(np.float32),(0,0),halo[1])/255*halo[2]; b=np.array(im).astype(float); b[...,:3]=b[...,:3]*(1-g[...,None])+np.array(halo[0])*g[...,None]; im=Image.fromarray(b.astype(np.uint8),'RGBA')
    im.alpha_composite(l); return im
def fog(im,y0,col,am,k=4):
    W,H=im.size; Y,X=np.mgrid[0:H,0:W]; X=X//k*k; Y=Y//k*k; e=y0+14*np.sin(X/W*9)+8*np.sin(X/W*23+1); g=np.clip((Y-e)/(H-y0),0,1); g=np.floor(g*9)/9*am; a=np.array(im).astype(float); a[...,:3]=a[...,:3]*(1-g[...,None])+np.array(col)*g[...,None]; return Image.fromarray(a.astype(np.uint8),'RGBA')
def sparks(im,n,seed,mid,k=4):
    r=random.Random(seed); W,H=im.size; a=np.array(im)
    for _ in range(n):
        x,y=int(r.uniform(0,W))//k*k,int(r.uniform(H*.1,H))//k*k; s=k*r.choice((1,1,1,2)); c=r.choice(((255,214,110),(255,170,60))) if x<mid else r.choice(((255,60,50),(255,110,70))); a[y:y+s,x:x+s,:3]=c
    return Image.fromarray(a,'RGBA')
CLEAN=False; DIM=.76
def steel(f):
    a=np.array(f); bb=f.getbbox(); R,G,B=[a[...,i].astype(int) for i in range(3)]
    m=(a[...,3]>0)&(R>225)&(G>175)&(R-B>40); X=np.where(m.sum(0)>12)[0]; m[:,:X.max()-9]=0; m[bb[1]+64:]=0; m[:,X.max()+2:]=0   # the glowing blade only
    l=np.clip((B[m]-60)/140.,0,1)[:,None]; a[m,:3]=np.array([148,182,206])*(1-l)+np.array([222,238,246])*l; return Image.fromarray(a)
def logo(im,w,x,y,shade=.55,crop=None):
    im=dim(im,np.full(im.size[::-1],DIM))
    if CLEAN: return im
    L=LOGO.crop(crop or LOGO.getbbox()); h=round(L.height*w/L.width); L=L.convert('RGBa').resize((w,h),Image.LANCZOS).convert('RGBA'); W,H=im.size
    if shade: Y,X=np.mgrid[0:H,0:W]; g=np.clip(1.15-np.hypot((X-x)/(w*.62),(Y-y)/(h*.66)),0,1); g=np.minimum(g*1.6,1)*shade; im=dim(im,1-g)
    l=Image.new('RGBA',im.size); l.paste(L,(int(x-w/2),int(y-h/2)))
    al=cv2.GaussianBlur(np.array(l)[...,3].astype(np.float32),(0,0),max(3,w/90)); b=np.array(im).astype(float); b[...,:3]*=(1-al/255*.8)[...,None]; im=Image.fromarray(b.astype(np.uint8),'RGBA'); im.alpha_composite(l); return im
def vig(im,s=.55): W,H=im.size; Y,X=np.mgrid[0:H,0:W]; d=np.hypot((X-W/2)/(W*.62),(Y-H/2)/(H*.62)); return dim(im,1-np.clip(d-.55,0,1)*s)
GR=(1,(255,206,110),.85); RR=(-1,(255,74,60),.85); G2=(1,(150,190,255),.6); GH=((255,170,60),14,.55); RH=((210,24,40),16,.6)
F=lambda n,r,i,k,**a: fig('fighters',n,r,i,k,rim=a.pop('rim',GR),**a)
E=lambda n,r,i,k,**a: fig('enemies',n,r,i,k,flip=True,rim=a.pop('rim',RR),**a)
JS=lambda k: wrap(steel(spr('fighters','john','special',4)),k,False,GR,0)
def main():
    W,H=1232,706; im=back(W,H,'grave',3,470,400,b=.8); im=glow(im,640,380,640,380,(255,90,40),.5)
    for x,y,n,r,i in ((1010,330,'zombie_thrower','stand',2),): im=put(im,E(n,r,i,3,dark=.4),x,y)
    im=put(im,E('zombie','swing',2,4,dark=.05),868,388,RH); im=put(im,E('werewolf','swing',0,4),950,572,RH); im=put(im,E('skeleton_archer','shoot',2,4),1140,418,RH)
    im=put(im,E('skeleton','swing',0,4),722,502,RH)
    im=put(im,F('jane','range',2,4),448,470,GH)
    im=fog(im,470,(40,14,48),.75)
    im=put(im,JS(5),150,790,GH); im=put(im,E('zombie_runner','walk',2,5),1130,800,RH)
    im=sparks(im,60,3,W/2); im=vig(im,.4); return logo(im,560,640,520,shade=.3)
def hero():      # drawn at half size and doubled, so the pixels stay sharp at 3840x1240. No logo: Steam lays its own over it
    W,H=1920,620; im=back(W,H,'grave',3,470,330,b=.85); im=glow(im,960,330,900,380,(255,90,40),.5)
    for x,y,n,r,i in ((1215,322,'zombie_runner','walk',5),(1400,316,'zombie_thrower','stand',2),(1690,322,'zombie','walk',5),(1845,330,'zombie_runner','walk',2)): im=put(im,E(n,r,i,3,dark=.4),x,y)
    im=put(im,E('skeleton_archer','shoot',2,4,dark=.04),1610,430,RH); im=put(im,E('zombie','swing',2,4,dark=.05),1265,455,RH); im=put(im,E('werewolf','pounce',1,4,dark=.03),1790,500,RH); im=put(im,E('werewolf','swing',0,4),1420,500,RH)
    im=put(im,E('skeleton','swing',0,4),1100,512,RH)
    im=put(im,F('jane','range',2,4),800,480,GH)
    im=fog(im,450,(40,14,48),.7)
    im=put(im,JS(5),500,745,GH); im=put(im,E('zombie_runner','walk',2,5),1610,745,RH)
    im=sparks(im,80,7,W/2); im=vig(im,.3); im=dim(im,np.full((H,W),.88)); return im.resize((W*2,H*2),0)
def header():
    W,H=920,430; im=back(W,H,'grave',2,330,235,b=.8); im=glow(im,475,240,480,250,(255,90,40),.5)
    im=put(im,E('zombie_thrower','stand',2,2,dark=.4),752,215)
    im=put(im,E('zombie','swing',2,3,dark=.05),645,284,RH); im=put(im,E('werewolf','swing',0,3),712,372,RH); im=put(im,E('skeleton_archer','shoot',2,3),850,300,RH)
    im=put(im,E('skeleton','swing',0,3),535,344,RH)
    im=put(im,F('jane','range',2,3),325,312,GH)
    im=fog(im,290,(40,14,48),.75)
    im=put(im,JS(3),100,470,GH); im=put(im,E('zombie_runner','walk',2,3),850,455,RH)
    im=sparks(im,40,5,W/2,3); im=vig(im,.4); return logo(im,372,462,308,shade=.3)
def tall(W,H,lw,seed,ly):
    import v
    J=lambda k:wrap(v.hum('john','block',1,4,60,-14,nod=20,twist=8,hf=(25,27,2),hn=(20,28,-12),sd=(.22,.80,.62),weapon='sword'),k,True,G3,0)
    N=lambda k:wrap(v.hum('jane','block',1,4,78,-14,nod=20,hf=(25,27,3),sd=(.18,.62,.78)),k,False,G3,0)
    A=dict(hn=(14,72,-20),hf=(24,56,16),lean=2,noclear=1)
    P={'z':('zombie','swing',1,6,-74,-26,dict(A,hy=44)),'y':('zombie','walk',5,8,-62,-24,dict(A,hy=38,hn=(20,64,-20))),'r':('zombie_runner','walk',2,8,-74,-26,dict(A,hy=62)),'w':('werewolf','swing',1,6,-68,-14,dict(A,hy=42,hn=(14,74,-24),hf=(16,72,24))),
       'a':('skeleton_archer','shoot',2,6,-45,-20,dict(hy=50,bow=.8,arrow=1,aim=(.574,.819,-.15),hf=(21,68,-22),hn=(3,45,-20),lean=2,twist=10))}
    def Q(c,k,fl,d): n,r,i,m,y,nd,kw=P[c]; return wrap(v.hum(n,r,i,m,y,28,nod=nd,**kw),k,fl,(1 if not fl else -1,(255,120,80),.7),d)
    im=back(W,H,'grave',3,470,int(H*.56),b=.62); lh=lw*.628; t=ly-lh/2; b=ly+lh/2; im=glow(im,W/2,t-40,W*.72,H*.42,(255,120,50),.5)
    im=put(im,J(4),W*.27,t+138,GH); im=put(im,N(4),W*.74,t+130,GH)
    im=fog(im,t+10,(36,10,40),.9); im=glow(im,W/2,H,W*.7,H*.34,(200,24,30),.45)
    B=W>700; K=5 if B else 4
    for c,x,top,k,fl,d in (('y',.45,b-4,4 if B else 3,0,.16),('a',.845 if B else .82,b-58,4,1,.04),('w',.17,b-40,K,0,.03),('r',.42,b+112,4,0,0),('z',.70,b+98,K,1,0)):
        f=Q(c,k,bool(fl),d); im=put(im,f,W*x,top+f.height,RH)
    im=sparks(im,30,seed,W); im=vig(im,.35); return logo(im,lw,W/2,ly,shade=.25)
def short(f,n):      # a slightly shorter blade, so the whole sword and more of John fit in the small capsule
    a=np.array(f.crop(f.getbbox())); return Image.fromarray(np.concatenate([a[:14],a[14+n:]]))
G3=(1,(255,206,110),.7)
def small():
    W,H=462,174; im=back(W,H,'grave',2,330,120,b=.6); im=glow(im,231,90,270,160,(255,70,30),.45)
    im=put(im,wrap(short(steel(spr('fighters','john','special',4)),16),2,False,GR,0),47,263,((255,170,60),7,.6)); im=put(im,E('zombie','swing',2,2),418,198,((210,24,40),7,.7))
    return logo(im,268,246,87,shade=.35)
def board(L,out):
    L=[i.convert('RGB') for i in L]; S=Image.new('RGB',(2080,1290),(27,40,56)); s=L[0]
    for i,p in ((L[2],(20,20)),(s,(1290,20)),(s.resize((184,69),1),(1290,214)),(s.resize((120,45),1),(1500,214)),(L[1],(20,760)),(L[3],(1310,330)),(L[4].resize((330,495),1),(960,770))): S.paste(i,p)
    S.save(out)
def loading():      # the game's own loading / title picture: no logo, and the middle of the bottom edge stays quiet for the text and the bar
    import v
    W,H=1920,1080; im=back(W,H,'grave',4,470,600,b=.8); im=glow(im,960,560,1050,640,(255,96,44),.62)
    EL=lambda n,r,i,k,d=0: fig('enemies',n,r,i,k,flip=False,rim=(1,(255,110,70),.8),dark=d); BIG=((170,24,40),26,.45)
    im=put(im,EL('zombie_boss','walk',2,6,.36),178,858,BIG); im=put(im,E('werewolf_boss','swing',1,6,dark=.34),1560,868,BIG)
    for x,y,f in ((395,640,EL('zombie_runner','walk',2,4,.5)),(700,560,EL('zombie_thrower','stand',2,4,.55)),(980,616,E('zombie','walk',5,4,dark=.55)),(1130,628,E('skeleton','stand',0,4,dark=.55)),(1850,640,E('zombie','swing',2,4,dark=.5))): im=put(im,f,x,y)
    im=sparks(im,110,9,W/2); im=fog(im,590,(48,16,46),.5)
    im=put(im,EL('werewolf','swing',0,5,.05),500,800,RH); im=put(im,EL('skeleton','swing',0,5,.02),205,900,RH)
    im=put(im,E('skeleton_archer','shoot',2,5,dark=.04),1800,790,RH); im=put(im,E('zombie','swing',2,5,dark=.02),1590,850,RH)
    G=((255,170,60),20,.6); im=put(im,F('jane','range',2,6),1235,850,G); im=put(im,wrap(spr('fighters','john','melee',3),6,True,(-1,(255,206,110),.85),0),650,890,G)
    im=fog(im,860,(26,8,30),.85)
    A=dict(hn=(14,72,-20),hf=(24,56,16),lean=2,noclear=1); a=wrap(v.hum('zombie','swing',1,6,-74,28,nod=-26,hy=44,**A),8,False,(1,(255,120,80),.8),.3); b=wrap(v.hum('werewolf','swing',1,6,-68,28,nod=-14,hy=42,**dict(A,hn=(14,74,-24),hf=(16,72,24))),8,True,(-1,(255,120,80),.8),.3)
    im=put(im,a,170,800+a.height,RH); im=put(im,b,1720,740+b.height,RH)
    return vig(im,.35)
if __name__=='__main__':
    O=os.path.join(ROOT, 'promo', ''); N=dict(small_capsule_462x174=small,header_capsule_920x430=header,main_capsule_1232x706=main,vertical_capsule_748x896=lambda:tall(748,896,530,8,446),library_capsule_600x900=lambda:tall(600,900,470,14,446),library_hero_3840x1240=hero,loading_screen_1920x1080=loading)
    for n in sys.argv[1:] or N: f=next(k for k in N if k.startswith(n)) if n not in N else n; N[f]().convert('RGB').save(O+f+'.png')      # e.g. capsules.py main library_hero
