// tiny orthographic distance-field renderer: x right, y up, z into the screen. Works on eight neighbouring rays at a time.
// g++ -O3 -march=native -ffast-math -fopenmp -shared -fPIC sdf.cpp -o sdf.so
#include <math.h>
#include <string.h>
#define NF 28
#define N 8
typedef const float *Pf;
typedef float F __attribute__((vector_size(32)));
typedef int I __attribute__((vector_size(32)));
enum{T_,G_,M_,O_,K_,D_=5,BX=24,BY,BZ,BR};
#define LI static inline __attribute__((always_inline))
LI F S(float a){F v;for(int i=0;i<N;i++)v[i]=a;return v;}
LI F sq(F a){F r;for(int i=0;i<N;i++)r[i]=sqrtf(a[i]);return r;}
LI F mn(F a,F b){return a<b?a:b;}
LI F mx(F a,F b){return a>b?a:b;}
LI F ab(F a){return a<0?-a:a;}
LI F c01(F a){return mx(mn(a,S(1)),S(0));}
LI int any(I m){int r=0;for(int i=0;i<N;i++)r|=m[i];return r;}
LI F dt(const F*a,const float*b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
static inline float d3(const float*a,const float*b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
static F prim(Pf p,const F*q){
  int t=(int)p[T_];Pf d=p+D_;
  if(t==0||t==2){F r[3]={q[0]-d[0],q[1]-d[1],q[2]-d[2]},l[3]={dt(r,d+3),dt(r,d+6),dt(r,d+9)};
    if(t==0){F a=S(0),b=S(0);for(int i=0;i<3;i++){float v=1/d[12+i];F u=l[i]*v;a+=u*u;u*=v;b+=u*u;}a=sq(a);b=sq(b)+1e-6f;
      float m=d[12];for(int i=1;i<3;i++)if(d[12+i]<m)m=d[12+i];return a<.2f?(a-1)*m:a*(a-1)/b;}
    float rr=d[15];F s=S(0),m=S(-1e9);for(int i=0;i<3;i++){F u=ab(l[i])-(d[12+i]-rr);m=mx(m,u);u=mx(u,S(0));s+=u*u;}return sq(s)+mn(m,S(0))-rr;}
  if(t==1){float a[3]={d[3]-d[0],d[4]-d[1],d[5]-d[2]};F ap[3]={q[0]-d[0],q[1]-d[1],q[2]-d[2]};F h=c01(dt(ap,a)*(1/(d3(a,a)+1e-6f)));
    F s=S(0);for(int i=0;i<3;i++){F u=ap[i]-a[i]*h;s+=u*u;}return sq(s)-(d[6]+(d[7]-d[6])*h);}
  // thick triangle
  float a[3],b[3],c[3],n[3];F pa[3],pb[3],pc[3];for(int i=0;i<3;i++){a[i]=d[3+i]-d[i];b[i]=d[6+i]-d[3+i];c[i]=d[i]-d[6+i];pa[i]=q[i]-d[i];pb[i]=q[i]-d[3+i];pc[i]=q[i]-d[6+i];}
  #define CR(o,u,v) o[0]=u[1]*v[2]-u[2]*v[1];o[1]=u[2]*v[0]-u[0]*v[2];o[2]=u[0]*v[1]-u[1]*v[0];
  CR(n,a,c);float x[3],y[3],z[3];CR(x,a,n);CR(y,b,n);CR(z,c,n);
  I in=(dt(pa,x)>0)&(dt(pb,y)>0)&(dt(pc,z)>0);F m=S(1e18);const float*e[3]={a,b,c};const F*w[3]={pa,pb,pc};
  for(int j=0;j<3;j++){F h=c01(dt(w[j],e[j])*(1/(d3(e[j],e[j])+1e-9f))),s=S(0);for(int i=0;i<3;i++){F u=w[j][i]-e[j][i]*h;s+=u*u;}m=mn(m,s);}
  F f=dt(pa,n);m=in?f*f*(1/(d3(n,n)+1e-9f)):m;return sq(m)-d[9];
}
LI F lbs(Pf p,const F*q){F a=q[0]-p[BX],b=q[1]-p[BY],c=q[2]-p[BZ];return sq(a*a+b*b+c*c)-p[BR];}      // the least a part can be away (its bounding sphere): parts that cannot matter are passed over
static F map(Pf P,const int*id,int n,const F*q,F*mat,F*grp,F*part=0){
  F best=S(1e9);int i=0;*mat=S(0);*grp=S(0);F pi_=S(-1);
  while(i<n){int g=(int)P[id[i]*NF+G_];F d=S(1e9),md=S(1e9),m=S(0),pt=S(-1);int on=0;
    for(;i<n&&(int)P[id[i]*NF+G_]==g;i++){Pf p=P+id[i]*NF;float k=p[K_];F lb=lbs(p,q);
      if(p[O_]>0){if(!on||!any(lb<4.f))continue;F e=prim(p,q);I c=(-e>d-.05f)&(d<1e8f);m=c?S(p[M_]):m;md=c?S(-1e9):md;d=mx(d,-e);}
      else{if(!any((lb<=best+k)|(lb<=.5f)))continue;F e=prim(p,q);I c=e<md;md=c?e:md;m=c?S(p[M_]):m;if(part)pt=c?S((float)id[i]):pt;
        if(k>0&&on){F h=mx(k-ab(d-e),S(0))*(1/k);h=d<1e8f?h:S(0);d=mn(d,e)-h*h*(k*.25f);}else d=mn(d,e);on=1;}}
    if(on){I c=d<best;best=c?d:best;*mat=c?m:*mat;*grp=c?S((float)g):*grp;if(part)pi_=c?pt:pi_;}}
  if(part)*part=pi_;return best;}
#define TL 8
#define NO 8
// out: mat,grp,depth,nx,ny,nz,shadow,part   (od: only the first three)
static void rend(Pf P,int n,int W,int H,int ss,float ax,float ay,const float*L,float*out,int od){
  int w=W*ss,h=H*ss;
  #pragma omp parallel for schedule(dynamic,1)
  for(int tj=0;tj<h;tj+=TL){int tl[2048],id[1024];for(int ti=0;ti<w;ti+=TL){
    int nt=0;float cx=(ti+TL*.5f)/ss-ax,cy=ay-(tj+TL*.5f)/ss,hr=TL*.7072f/ss;
    for(int j=tj;j<tj+TL&&j<h;j++)for(int i=ti;i<ti+TL&&i<w;i++){float*o=out+(size_t)(j*w+i)*NO;memset(o,0,NO*4);o[0]=-1;o[2]=1e6;}
    for(int a=0;a<n&&nt<2048;a++){Pf p=P+a*NF;float u=cx-p[BX],v=cy-p[BY],r=p[BR]+1.5f+hr;if(u*u+v*v<r*r)tl[nt++]=a;}
    if(!nt)continue;
    for(int j=tj;j<tj+TL&&j<h;j+=2)for(int i=ti;i<ti+TL&&i<w;i+=4){
    F x,y;I act;for(int k=0;k<N;k++){int X=i+(k&3),Y=j+(k>>2);x[k]=(X+.5f)/ss-ax;y[k]=ay-(Y+.5f)/ss;act[k]=X<w&&Y<h?-1:0;}
    int m=0;F z0=S(1e9),z1=S(-1e9);
    for(int b=0;b<nt&&m<1024;b++){int a=tl[b];Pf p=P+a*NF;float r=p[BR]+1.5f;F u=x-p[BX],v=y-p[BY],s=r*r-u*u-v*v;I c=s>0;if(any(c&act)){id[m++]=a;if(p[O_]==0){s=sq(mx(s,S(0)));z0=c?mn(z0,p[BZ]-s):z0;z1=c?mx(z1,p[BZ]+s):z1;}}}
    act&=z1>z0;if(!any(act))continue;
    F q[3]={x,y,z0},mt=S(0),gr=S(0),a_,b_;I hit=act^act;
    for(int s=0;s<220;s++){F d=map(P,id,m,q,&a_,&b_);I c=act&(d<.02f);mt=c?a_:mt;gr=c?b_:gr;hit|=c;act&=~c;q[2]+=act?mx(d*.8f,S(.02f)):S(0);act&=q[2]<z1;if(!any(act))break;}
    if(!any(hit))continue;F nn[3],sh=S(0),pr=S(-1);
    if(!od){map(P,id,m,q,&a_,&b_,&pr);
      int nid[1024],nm=0;for(int a=0;a<m;a++)if(any(hit&(lbs(P+id[a]*NF,q)<3.f+P[id[a]*NF+K_])))nid[nm++]=id[a];
      float e=.25f;for(int c=0;c<3;c++){F u[3]={q[0],q[1],q[2]},v[3]={q[0],q[1],q[2]};u[c]+=e;v[c]-=e;nn[c]=map(P,nid,nm,u,&a_,&b_)-map(P,nid,nm,v,&a_,&b_);}
      F l=1.f/(sq(nn[0]*nn[0]+nn[1]*nn[1]+nn[2]*nn[2])+1e-9f);for(int c=0;c<3;c++)nn[c]*=l;
      act=hit&(dt(nn,L)>-.40f);      // (turned right away from the light: a shadow would change nothing)
      if(any(act)){int m2=0;for(int a=0;a<n&&m2<1024;a++){Pf p=P+a*NF;float r=p[BR]+1.5f;F u[3]={p[BX]-q[0],p[BY]-q[1],p[BZ]-q[2]},t=dt(u,L);if(any(act&(u[0]*u[0]+u[1]*u[1]+u[2]*u[2]-t*t<r*r)&(t>-r)))id[m2++]=a;}
        F t=S(1.6f);for(int s=0;s<60;s++){F u[3];for(int c=0;c<3;c++)u[c]=q[c]+nn[c]*.5f+t*L[c];F d=map(P,id,m2,u,&a_,&b_);I c=act&(d<.05f);sh=c?S(1):sh;act&=~c;t+=mx(d*.85f,S(.15f));act&=t<60;if(!any(act))break;}}
    }
    for(int k=0;k<N;k++)if(hit[k]){float*o=out+(size_t)((j+(k>>2))*w+i+(k&3))*NO;o[0]=mt[k];o[1]=gr[k];o[2]=q[2][k];if(!od){for(int c=0;c<3;c++)o[3+c]=nn[c][k];o[6]=sh[k];o[7]=pr[k];}}
  }}}}

// ---------------------------------------------------------------------------------------------- what the surface is made of
// Every pattern is fixed to the part it lies on (u = the way along it, y = the way round it, both in pixels), so it moves with the body. The answer is in tones: + lighter, - darker.
static inline float hs(int a,int b,int s){unsigned h=(unsigned)a*374761393u+(unsigned)b*668265263u+(unsigned)s*2246822519u;h=(h^(h>>13))*1274126177u;h^=h>>16;return (h&0xffffff)/16777216.f;}
static float vn(float x,float y,int s){int i=(int)floorf(x),j=(int)floorf(y);float a=x-i,b=y-j;a=a*a*(3-2*a);b=b*b*(3-2*b);return (hs(i,j,s)*(1-a)+hs(i+1,j,s)*a)*(1-b)+(hs(i,j+1,s)*(1-a)+hs(i+1,j+1,s)*a)*b;}
static inline float ss(float a,float b,float x){float t=(x-a)/(b-a);t=t<0?0:t>1?1:t;return t*t*(3-2*t);}
static inline float rg(float x){float f=x-floorf(x);f=fabsf(f-.5f)*2;return f;}      // 0 in the middle of every unit, 1 at its ends
enum{NONE,CLOTH,SOFT,LEATHER,METAL,FUR,FLESH,BONE,WOOD,HAIR,GOLD,HIDE,STRAW,SCALE,FEATHER,WRAP};
static float pat(int k,float u,float y,float L,float r,float th,int sd,int lim){
  float d=0,e=u<L-u?u:L-u,v;
  switch(k){
  case CLOTH:      // a few creases gather where a sleeve or a leg bends; between them long soft folds
    if(lim&&L>6){float w=1-ss(1.f,L*.5f<6.f?L*.5f:6.f,e),sg=hs(sd,3,1)<.5f?1:-1;v=(u<L*.5f?u:L-u)/3.6f+y*.20f*sg+.5f*sinf(y*.4f+sd);float c=floorf(v),f=v-c;w*=ss(.42f,.55f,vn(y*.22f+c*3.1f,c,sd+4));d-=.8f*w*ss(.56f,.70f,f)*(1-ss(.90f,1,f));d+=.45f*w*ss(.08f,.2f,f)*(1-ss(.3f,.45f,f));}
    v=vn(u*.11f,y*.32f+sd,sd);d-=.60f*ss(.60f,.68f,v);d+=.45f*ss(.63f,.72f,1-v);break;
  case SOFT:v=vn(u*.09f,y*.24f,sd);d=-.6f*ss(.60f,.68f,v)+.45f*ss(.64f,.73f,1-v);break;      // heavy cloth, hats: a few broad folds
  case LEATHER:if(lim&&L>5){float w=1-ss(.8f,4.6f,e);v=(u<L*.5f?u:L-u)/2.1f+.25f*sinf(y*.7f+sd);d-=.75f*w*ss(.55f,.75f,v-floorf(v));}
    v=vn(u*.42f,y*.20f,sd+7);d+=.65f*ss(.72f,.80f,v);v=vn(u*.22f,y*.5f,sd+9);d-=.55f*ss(.72f,.80f,v);break;      // creased, rubbed light in places
  case METAL:v=vn(u*.16f+y*.10f,y*.05f,sd);d=.95f*ss(.64f,.74f,v)-.65f*ss(.68f,.78f,1-v);v=vn(u*.75f+y*.6f,y*.22f-u*.1f,sd+5);d-=.6f*ss(.80f,.86f,v);break;      // the light breaks up along it; a few scratches
  case GOLD:v=vn(u*.30f,y*.30f,sd);d=.8f*ss(.62f,.72f,v)-.7f*ss(.66f,.76f,1-v);break;
  case FUR:{int row=(int)floorf(y/1.55f+.35f*sinf(u*.35f+sd));float q=u/5.4f+hs(row,1,sd)*7+.12f*sinf(y);int c=(int)floorf(q);float f=q-c,h=hs(row,c,sd+3);d=h<.36f?-1.0f*ss(0,.25f,f)*(1-ss(.72f,1,f)):h>.70f?.80f*ss(0,.2f,f)*(1-ss(.6f,1,f)):0;v=vn(u*.10f,y*.14f,sd+11);d+=.35f*(ss(.4f,.75f,v)*2-1);}break;      // short strokes, all lying the same way
  case HAIR:{float st=1.75f,q=(y+.9f*sinf(u*.17f+sd))/st;if(r>7){float n=floorf(6.2832f*(r>14?14:r)/st);q=th*n/6.2832f+.35f*sinf(u*.2f+sd);}int c=(int)floorf(q);float h=hs(c,0,sd),g=vn(u*.13f+h*9,c*.7f,sd+2);d=h<.38f?-1.05f*ss(.30f,.42f,g):h>.68f?.75f*ss(.34f,.46f,g):0;}break;
  case FLESH:v=vn(u*.24f,y*.24f,sd);d=-.75f*ss(.62f,.68f,v)-.5f*ss(.78f,.82f,v)+.5f*ss(.70f,.76f,1-v);v=vn(u*.8f,y*.8f,sd+4);d-=.55f*ss(.80f,.85f,v);break;      // dead skin: blotches and pits
  case HIDE:v=vn(u*.30f,y*.22f,sd);d=-.65f*ss(.62f,.70f,v)+.5f*ss(.68f,.75f,1-v);v=vn(u*.30f,y*.95f,sd+6);d-=.5f*ss(.76f,.82f,v);break;
  case BONE:v=vn(u*.33f,y*.5f,sd);d=-.55f*ss(.70f,.76f,v);v=fabsf(vn(u*.22f,y*.55f+9,sd+2)-.5f);if(vn(u*.1f,y*.1f,sd+8)>.5f)d-=1.0f*(1-ss(.012f,.045f,v));if(lim&&L>7)d-=.5f*(1-ss(.6f,2.6f,e));break;      // hairline cracks, darker by the joints
  case WOOD:v=rg(y/2.1f+.55f*vn(u*.10f,y*.2f,sd)+.2f*sinf(u*.12f));d=-.95f*(1-ss(.14f,.36f,v))*ss(.30f,.42f,vn(u*.16f,floorf(y/2.1f),sd+3))+.45f*ss(.78f,.92f,v)*ss(.5f,.6f,vn(u*.1f,y*.5f,sd+5));break;
  case STRAW:{int c=(int)floorf(y/1.5f+.5f*sinf(u*.3f+sd));float h=hs(c,(int)floorf(u/7.f+hs(c,2,sd)*3),sd);d=h<.33f?-.95f:h>.72f?.75f:0;}break;
  case SCALE:{float s_=2.9f,row=floorf(u/s_),f=y/s_+.5f*fmodf(fabsf(row),2);f=f-floorf(f)-.5f;float t=u/s_-row,q=sqrtf(f*f*1.04f+t*t);d=-1.15f*(1-ss(.05f,.13f,fabsf(q-.62f)))+.6f*(1-ss(.26f,.42f,q));}break;
  case FEATHER:{float s_=4.2f,row=floorf(u/s_),f=y/2.6f+.5f*fmodf(fabsf(row),2);f=f-floorf(f)-.5f;float t=u/s_-row;d=-.9f*ss(.70f,.85f,t+f*f*1.6f)+.5f*(1-ss(.08f,.2f,fabsf(f)))*(1-ss(.5f,.7f,t));}break;
  case WRAP:v=vn(u*.28f,y*.16f,sd);d=-.6f*ss(.62f,.70f,v)+.45f*ss(.68f,.75f,1-v);v=rg(u*.55f+y*.5f);d-=.25f*(1-ss(.1f,.4f,v));break;
  }
  return d;
}
// P = the scaled parts, R = fine pixels per pixel, z = how large the pattern is drawn, kind/amp = for every material
void surface(Pf P,int n,int w,int h,float R,float ox,float oy,float z,const float*kind,const float*amp,const float*buf,float*out){
  float K=1/(R*z);int first[4096];for(int i=0;i<4096;i++)first[i]=-1;for(int i=0;i<n;i++){int g=(int)P[i*NF+G_]&4095;if(first[g]<0)first[g]=i;}
  for(int j=0;j<h;j++)for(int i=0;i<w;i++){const float*o=buf+(size_t)(j*w+i)*NO;float*r_=out+(size_t)j*w+i;*r_=0;if(o[0]<0||o[7]<0)continue;int m=(int)o[0],k=(int)kind[m];if(!k)continue;
    int pi=(int)o[7];Pf p=P+pi*NF,d=p+D_;int t=(int)p[T_],g=(int)p[G_],sd=(g*31+(pi-first[g&4095])*7)&1023;float q[3]={i+.5f-ox,oy-(j+.5f),o[2]*R},a[3],c[3],L,r;int lim=0;
    if(t==1){float s=0;for(int e=0;e<3;e++){a[e]=d[3+e]-d[e];c[e]=d[e];s+=a[e]*a[e];}L=sqrtf(s)+1e-6f;for(int e=0;e<3;e++)a[e]/=L;r=(d[6]+d[7])*.5f;lim=1;}
    else if(t==0||t==2){int b=0;for(int e=1;e<3;e++)if(d[12+e]>d[12+b]*1.12f)b=e;if(d[12+b]<1.12f*fminf(d[12],fminf(d[13],d[14])))b=1;L=d[12+b];for(int e=0;e<3;e++){a[e]=d[3+3*b+e];c[e]=d[e]-a[e]*L;}L*=2;r=(d[12]+d[13]+d[14]-d[12+b])*.5f;}
    else{float s=0;for(int e=0;e<3;e++){a[e]=d[6+e]-d[3+e];s+=a[e]*a[e];}L=sqrtf(s)+1e-6f;for(int e=0;e<3;e++){a[e]/=L;c[e]=d[e];}r=1e3f;if(k==CLOTH||k==SOFT||k==FUR||k==HAIR)continue;}
    float v[3]={q[0]-c[0],q[1]-c[1],q[2]-c[2]},u=d3(v,a),see[3]={a[2]*a[0],a[2]*a[1],a[2]*a[2]-1},l=sqrtf(d3(see,see));      // 0 = the middle of what the camera sees
    if(l<.05f){see[0]=1;see[1]=0;see[2]=0;l=1;}for(int e=0;e<3;e++)see[e]/=l;float e2[3];CR(e2,a,see);float X=d3(v,see),Y=d3(v,e2),th=atan2f(Y,X),y=t==3?Y:th*r;
    *r_=amp[m]*pat(k,u*K,y*K,L*K,r*K,th,sd,lim);}
}
extern "C" {
void surfaces(Pf P,int n,int w,int h,float R,float ox,float oy,float z,const float*kind,const float*amp,const float*buf,float*out){surface(P,n,w,h,R,ox,oy,z,kind,amp,buf,out);}
void render(Pf P,int n,int W,int H,int ss,float ax,float ay,const float*L,float*out){rend(P,n,W,H,ss,ax,ay,L,out,0);}
void depths(Pf P,int n,int W,int H,int ss,float ax,float ay,const float*L,float*out){rend(P,n,W,H,ss,ax,ay,L,out,1);}
}
