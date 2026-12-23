// Ash column as a true volume: density = tower + umbrella + base surge, grown with packed round heads (inverted cell noise) at six sizes, eroded at the skin.
// Ray-marched on the CPU with sun shadows, sky light from 26 directions, soft many-times-scattered light, lightning inside, falling ash, and air in front. Units km.
// gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC vol.c -o vol.so -lm        (column.py does this by itself)
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define NB 192
#define CB 12
#define NP 128
#define CP 16
typedef float f; typedef struct{f x,y,z;} v3;
typedef struct{ f D,top,up,down,near_,away,lean,trunk,soft,sigT,sigU,seed,time,surge,fall,hz,re,under,umbthick,ragged; } Par;
static f *BT,*PT; static Par K; static f prof[512]; // trunk radius by height, 0..40 km
static inline f cl(f a,f lo,f hi){return a<lo?lo:a>hi?hi:a;} static inline f ss(f a,f b,f x){f t=cl((x-a)/(b-a),0,1);return t*t*(3-2*t);} static inline f mix(f a,f b,f t){return a+(b-a)*t;}
static uint32_t h3(int x,int y,int z,int s){uint32_t h=x*374761393u+y*668265263u+z*2147483647u+s*1274126177u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=2246822519u;return h^(h>>13);}
static f rnd(uint32_t h){return (h&0xffffff)/16777216.f;}
static int md(int a,int n){a%=n;return a<0?a+n:a;}
void init(void){
  if(BT)return; BT=malloc(sizeof(f)*NB*NB*NB); PT=malloc(sizeof(f)*NP*NP*NP);
  #pragma omp parallel for schedule(dynamic)
  for(int i=0;i<NB;i++)for(int j=0;j<NB;j++)for(int k=0;k<NB;k++){ f x=(i+.5f)*CB/NB,y=(j+.5f)*CB/NB,z=(k+.5f)*CB/NB; int a=x,b=y,c=z; f m=9;
    for(int u=-1;u<2;u++)for(int v=-1;v<2;v++)for(int w=-1;w<2;w++){int A=md(a+u,CB),B=md(b+v,CB),C=md(c+w,CB);uint32_t h=h3(A,B,C,1),g=h3(A,B,C,2),e=h3(A,B,C,3),q=h3(A,B,C,4); f dx=a+u+.05f+.9f*rnd(h)-x,dy=b+v+.05f+.9f*rnd(g)-y,dz=c+w+.05f+.9f*rnd(e)-z; f d=sqrtf(dx*dx+dy*dy+dz*dz)-(rnd(q)-.5f)*.42f; if(d<m)m=d;}
    f t=m/.86f; if(m<0)t=0; BT[(i*NB+j)*NB+k]=sqrtf(cl(1.02f-t*t,.0004f,1)); }
  #pragma omp parallel for
  for(int i=0;i<NP;i++)for(int j=0;j<NP;j++)for(int k=0;k<NP;k++){ f x=(f)i*CP/NP,y=(f)j*CP/NP,z=(f)k*CP/NP; int a=x,b=y,c=z; f fx=x-a,fy=y-b,fz=z-c,s=0;
    for(int u=0;u<2;u++)for(int v=0;v<2;v++)for(int w=0;w<2;w++){uint32_t h=h3(md(a+u,CP),md(b+v,CP),md(c+w,CP),9); f gx=rnd(h)*2-1,gy=rnd(h*2654435761u+77)*2-1,gz=rnd(h*1597334677u+991)*2-1; f wx=u?fx:1-fx,wy=v?fy:1-fy,wz=w?fz:1-fz; wx=wx*wx*wx*(wx*(wx*6-15)+10);wy=wy*wy*wy*(wy*(wy*6-15)+10);wz=wz*wz*wz*(wz*(wz*6-15)+10); s+=wx*wy*wz*(gx*(fx-u)+gy*(fy-v)+gz*(fz-w));}
    PT[(i*NP+j)*NP+k]=s*2.6f; }
}
static inline f tri(const f*T,int N,f x,f y,f z){ f a=floorf(x),b=floorf(y),c=floorf(z); int i=md((int)a,N),j=md((int)b,N),k=md((int)c,N); f u=x-a,v=y-b,w=z-c; int i1=i+1==N?0:i+1,j1=j+1==N?0:j+1,k1=k+1==N?0:k+1; const f*p=T+i*N*N,*q=T+i1*N*N; int J=j*N,J1=j1*N;
  f A=p[J+k]+(p[J+k1]-p[J+k])*w,B=p[J1+k]+(p[J1+k1]-p[J1+k])*w,C=q[J+k]+(q[J+k1]-q[J+k])*w,D=q[J1+k]+(q[J1+k1]-q[J1+k])*w; A+=(B-A)*v; C+=(D-C)*v; return A+(C-A)*u;}
static inline f pn(v3 p,f s,f o){f k=(f)NP/CP/s; return tri(PT,NP,p.x*k+o*13.7f,p.y*k+o*5.1f,p.z*k+o*29.3f);}
static inline f bl(v3 p,f c,int r){ f x=p.x,y=p.y,z=p.z,k=(f)NB/CB/c; f a=.8f*x-.6f*z,b=.6f*x+.8f*z; if(r&1){x=a;z=b;} else {f q=.28f*x+.96f*y;y=.96f*x-.28f*y;x=q;} if(r&2){f q=.62f*y-.785f*z;z=.785f*y+.62f*z;y=q;} return tri(BT,NB,x*k+r*37.3f,y*k+r*11.9f,z*k+r*71.7f);}
static inline f fbm(v3 p,f s,int n,f o){f a=1,t=0;for(int i=0;i<n;i++){t+=a*pn(p,s,o+i*1.7f);s*=.49f;a*=.55f;}return t;}
typedef struct{f rho,sig,crease,um,tone;} Den;
static inline f smin(f a,f b,f k){f h=cl(.5f+.5f*(b-a)/k,0,1);return mix(b,a,h)-k*h*(1-h);}
// base distance (no heads), and how much this point belongs to the umbrella
static inline f base(v3 q,f*um,f*side,f*rnout){
  f z=q.z; f zi=cl(z,0,39.9f)*12.8f; int i=(int)zi; f R=(prof[i]+(prof[i+1]-prof[i])*(zi-i))*K.trunk; f cx=K.lean*powf(cl(z,0,40)/28.f,1.8f); v3 lo={0,0,z}; cx+=.55f*pn(lo,9,K.seed+3)*cl(z/6,0,1); f cy=.55f*pn(lo,8,K.seed+5)*cl(z/6,0,1);
  f dx=q.x-cx,dy=q.y-cy; f r=sqrtf(dx*dx+dy*dy); f dt=r-R; if(z<0)dt=fmaxf(dt,-z*2);
  f ztop=K.top-1.f; dt=fmaxf(dt,(z-ztop)*.9f);
  f ca=dy/(r+1e-4f),sa=dx/(r+1e-4f); f rx=sa>0?K.down:K.up,ry=ca>0?K.away:K.near_; f re=1/sqrtf(sa*sa/(rx*rx)+ca*ca/(ry*ry)); v3 e={sa*2.2f,ca*2.2f,0}; re*=1+K.ragged*fbm(e,1.1f,4,K.seed+7);
  f rn=r/re; f h=K.umbthick*(1-.62f*powf(cl(rn,0,1.4f),2.2f)); f zc=K.top-K.umbthick-.6f*rn*rn+.35f*sinf(rn*7+sa*2)*rn; if(rn<.4f)zc+=.9f*(1-rn/.4f);
  f dv=fabsf(z-zc)-h; f dh=(rn-1)*re*.75f; f du=dv>0&&dh>0?sqrtf(dv*dv+dh*dh):fmaxf(dv,dh);
  *side=(z-zc)/(h+.3f); *rnout=rn; f u=ss(1.5f,-1.5f,du-dt); *um=u; return smin(dt,du,3.2f*cl(re/14,.4f,1)); }
static inline v3 flow(v3 q,f um){ // the cloud's own movement: up the tower, outward in the umbrella
  q.z-=K.time*(1-um)*.9f; f k=1-um*K.time*.012f; q.x*=k;q.y*=k; return q; }
static Den dens(v3 q,int oct){ Den o={0,1,1,0,.5f}; f um,side,rn; f d=base(q,&um,&side,&rn); f lim=um>.02f?2.4f:2.1f; 
  if(d>lim){o.rho=-d+lim;return o;} f low=cl(q.z/7.f,.18f,1); f und=um*ss(.25f,-.35f,side); // the underside
  v3 p=flow(q,um); v3 w={p.x+.5f*pn(p,3.1f,21),p.y+.5f*pn(p,3.1f,22),p.z+.5f*pn(p,3.1f,23)}; p=w;
  static const f C[6]={4.4f,2.0f,.90f,.41f,.185f,.085f}, A[6]={1.75f,1.02f,.46f,.20f,.082f,.032f}; f cr=1; int s=(int)K.seed;
  f dd=d; dd-=.75f*fbm(p,7.f,2,K.seed+40)*cl(low*1.2f,0,1);
  for(int i=0;i<oct;i++){ f a=A[i]; if(i==0)a*=low; if(i==1)a*=mix(.55f,1,low); a*=mix(1,i<1?.62f:i<2?.80f:i<3?.62f:.28f,und); f g=.55f+.9f*cl(.5f+pn(p,C[i]*3.3f,50+i),0,1); f c=C[i]*mix(1,1.f,und); v3 pp=p; if(und>.01f&&i<3)pp.z=22+(pp.z-22)*mix(1,.62f,und); f b=bl(pp,c,s+i); dd-=a*g*(b-.42f); cr*=mix(1,.36f+.64f*b,(i<4?.72f:.45f)*mix(1,.55f,und)); }
  f wd=mix(mix(.10f,.30f,um),1.15f,und)*K.soft; f er=0; if(oct>3){er=fbm(p,mix(.55f,1.5f,um),um>.5f?4:3,60)*.5f; dd+=mix(.10f,.42f,um)*er*1.3f; if(um>.3f){v3 st={p.x*.35f,p.y*1.0f,p.z*1.6f}; dd+=um*.35f*fbm(st,2.4f,4,70)*mix(.5f,1.5f,und)*ss(.45f,1.f,rn);} }
  if(dd>0){o.rho=-dd;return o;} f x=cl(-dd/wd,0,1); o.rho=x*x*(3-2*x); if(und>.05f)o.rho=mix(o.rho,x*x,und); o.sig=mix(K.sigT,K.sigU,um); f thin=um*ss(.72f,1.05f,rn); o.sig*=1-.6f*thin; o.crease=cr; o.um=um; v3 t={p.x,p.y,p.z*.45f}; o.tone=cl(.5f+.75f*fbm(t,4.5f,4,80),0,1); return o; }
// low ring-shaped surges on the sea round the foot
static f surge(v3 q,f*cr){ if(K.surge<=0||q.z>2.2f)return 0; f r=sqrtf(q.x*q.x+q.y*q.y); if(r>11||r<.5f)return 0; v3 a={q.x,q.y,0}; f h=(.22f+.95f*cl(.40f+1.3f*pn(a,2.2f,90),0,1))*K.surge*ss(10.5f,2.6f,r+3.4f*pn(a,3.4f,95)); v3 p=q; p.x*=1;p.z*=1; f b=.42f*bl(p,.95f,7)+.33f*bl(p,.42f,8)+.25f*bl(p,.19f,9); *cr=.12f+.95f*b; f d=q.z-h*(1.75f*b-.10f); f x=cl(-d/.22f,0,1); return x*x*(3-2*x)*ss(.02f,.35f,h);}
// ash falling out below the umbrella: a broad faint veil, combed a little
static f fallout(v3 q){ if(K.fall<=0||q.z>K.top-2)return 0; f um,side,rn; v3 a=q; a.z=K.top-K.umbthick; f lag=(K.top-q.z)*.42f; a.x-=lag*.8f; f r=sqrtf(a.x*a.x+a.y*a.y); f ca=a.y/(r+1e-3f),sa=a.x/(r+1e-3f),rx=sa>0?K.down:K.up,ry=ca>0?K.away:K.near_; f rr=r*sqrtf(sa*sa/(rx*rx)+ca*ca/(ry*ry)); (void)um;(void)side;(void)rn;
  v3 s={a.x*1.f,a.y*.45f,q.z*.055f}; f n=cl(.52f+.95f*fbm(s,3.4f,4,100),0,1); f m=ss(1.02f,.62f,rr)*ss(3.f,7.f,r); return m*(.35f+n*n*1.3f)*mix(.5f,1.f,cl(q.z/(K.top-3),0,1)); }
// ---------- light grids
static f *G1,*G2; static int g1[3],g2[3]; static f o3[3],r1=.16f,r2=.64f; 
static inline f gl(const f*G,const int*n,f r,v3 q,int ch,int c){ f x=(q.x-o3[0])/r,y=(q.y-o3[1])/r,z=(q.z-o3[2])/r; x=cl(x,0,n[0]-1.01f);y=cl(y,0,n[1]-1.01f);z=cl(z,0,n[2]-1.01f); int i=x,j=y,k=z; f u=x-i,v=y-j,w=z-k; const f*p=G+((size_t)(i*n[1]+j)*n[2]+k)*ch+c; size_t X=(size_t)n[1]*n[2]*ch,Y=(size_t)n[2]*ch,Z=ch; f A=mix(p[0],p[Z],w),B=mix(p[Y],p[Y+Z],w),C=mix(p[X],p[X+Z],w),D=mix(p[X+Y],p[X+Y+Z],w); return mix(mix(A,B,v),mix(C,D,v),u); }
static int inbox(v3 q){return q.x>o3[0]&&q.y>o3[1]&&q.z>o3[2]&&q.x<o3[0]+r1*(g1[0]-2)&&q.y<o3[1]+r1*(g1[1]-2)&&q.z<o3[2]+r1*(g1[2]-2);}
static f depth(const f*S,v3 q,v3 d,f st,f gr,int n){ f t=0,T=0; for(int i=0;i<n;i++){ v3 a={q.x+d.x*(t+st*.5f),q.y+d.y*(t+st*.5f),q.z+d.z*(t+st*.5f)}; if(!inbox(a))break; T+=gl(S,g1,r1,a,1,0)*st; t+=st; st*=gr; if(T>60)break;} return T; }
void setup(const Par*k,const f*pr,const f*box,const f*sun,int nd,const f*dirs,const f*rad){ // sun dir(3); rad: colour of the light from each direction times its share of the sphere
  init(); K=*k; memcpy(prof,pr,sizeof(prof)); r1=box[6]; r2=r1*4; for(int i=0;i<3;i++){o3[i]=box[i]; g1[i]=(int)((box[3+i]-box[i])/r1)+2; g2[i]=(int)((box[3+i]-box[i])/r2)+2;} free(G1);free(G2); size_t N=(size_t)g1[0]*g1[1]*g1[2]; f*S=malloc(N*sizeof(f)); G1=malloc(N*sizeof(f)); G2=malloc((size_t)g2[0]*g2[1]*g2[2]*3*sizeof(f));
  #pragma omp parallel for schedule(dynamic)
  for(int i=0;i<g1[0];i++)for(int j=0;j<g1[1];j++)for(int m=0;m<g1[2];m++){ v3 q={o3[0]+i*r1,o3[1]+j*r1,o3[2]+m*r1}; Den d=dens(q,3); f c; S[((size_t)i*g1[1]+j)*g1[2]+m]=(d.rho>0?d.rho*d.sig:0)+surge(q,&c)*5+fallout(q)*K.fall; }
  v3 s={sun[0],sun[1],sun[2]};
  #pragma omp parallel for schedule(dynamic)
  for(int i=0;i<g1[0];i++)for(int j=0;j<g1[1];j++)for(int m=0;m<g1[2];m++){ v3 q={o3[0]+i*r1,o3[1]+j*r1,o3[2]+m*r1}; G1[((size_t)i*g1[1]+j)*g1[2]+m]=depth(S,q,s,r1,1.045f,90); }
  #pragma omp parallel for schedule(dynamic)
  for(int i=0;i<g2[0];i++)for(int j=0;j<g2[1];j++)for(int m=0;m<g2[2];m++){ v3 q={o3[0]+i*r2,o3[1]+j*r2,o3[2]+m*r2}; f L[3]={0,0,0}; for(int a=0;a<nd;a++){ v3 d={dirs[a*3],dirs[a*3+1],dirs[a*3+2]}; f T=depth(S,q,d,r1*1.5f,1.22f,24); f e=.6f*expf(-.55f*T)+.4f*expf(-.10f*T); for(int c=0;c<3;c++)L[c]+=rad[a*3+c]*e; } memcpy(G2+(((size_t)i*g2[1]+j)*g2[2]+m)*3,L,12); }
  free(S); }
static f air(v3 p,f dist,f z){ z=fmaxf(z,.05f); f col=(1-expf(-z/1.6f))*1.6f*.0165f/z; return expf(-dist*(col+.0040f)*K.hz); }
// out: rgba (premultiplied), lit: rgb of the lightning alone
void render(int w,int h,const f*win,const f*sunc,const f*sun,int nb,const f*bolt,const f*boltc,f*out,f*lit,int y0,int y1,const f*alb){
  v3 s={sun[0],sun[1],sun[2]}; f a0=win[0],a1=win[1],e0=win[2],e1=win[3];
  #pragma omp parallel for schedule(dynamic,2)
  for(int y=y0;y<y1;y++)for(int x=0;x<w;x++){ f az=a0+(x+.5f)/w*(a1-a0),el=e0+(y+.5f)/h*(e1-e0); v3 d={sinf(az)*cosf(el),cosf(az)*cosf(el),sinf(el)}; f T=1,A=0,C[3]={0,0,0},B[3]={0,0,0};
    f jit=fmodf(52.9829189f*fmodf(.06711056f*x+.00583715f*y,1.f),1.f); f t=fmaxf(K.D-K.near_*1.35f-3,1.f),t1=K.D*1.5f+70; if(K.D<60)t1=K.D+K.away*1.3f+45; int n=0;
    // where this ray passes each piece of lightning
    int nh=0; f ht[24],hi[24]; for(int b=0;b<nb&&nh<24;b++){ const f*P=bolt+b*8; v3 p={P[0],P[1]+K.D,P[2]},q={P[3],P[4]+K.D,P[5]}; f pt=p.x*d.x+p.y*d.y+p.z*d.z; if(pt<1)continue; f px=p.x-d.x*pt,py=p.y-d.y*pt,pz=p.z-d.z*pt; f qt=q.x*d.x+q.y*d.y+q.z*d.z; f qx=q.x-d.x*qt,qy=q.y-d.y*qt,qz=q.z-d.z*qt; f ux=qx-px,uy=qy-py,uz=qz-pz; f k=cl(-(px*ux+py*uy+pz*uz)/(ux*ux+uy*uy+uz*uz+1e-9f),0,1); f cx=px+ux*k,cy=py+uy*k,cz=pz+uz*k; f r2_=cx*cx+cy*cy+cz*cz,wd=fmaxf(P[6],.62f*(a1-a0)/w*mix(pt,qt,k)); f I=expf(-r2_/(wd*wd)); if(I>.004f){ht[nh]=mix(pt,qt,k);hi[nh++]=I*P[7]*.9f;} }
    f gx=0; while(t<t1&&n++<900&&T>.004f){ v3 p={d.x*t,d.y*t,d.z*t}; f zz=p.z+(p.x*p.x+p.y*p.y)/(2*K.re); if(zz>K.top+3.5f&&d.z>0)break; if(zz<-.25f)break; v3 q={p.x,p.y-K.D,zz};
      Den e=dens(q,6); f cs=1,sg=surge(q,&cs); f fo=K.fall>0?fallout(q)*K.fall:0; f st;
      if(e.rho<=0){ st=cl(-e.rho*.55f,.05f,1.2f); if(zz<2.6f&&q.x*q.x+q.y*q.y<150)st=fminf(st,.16f);} else st=cl(.38f/(e.sig),.035f,.22f)*K.soft; if(sg>0)st=fminf(st,.06f);
      f sig=(e.rho>0?e.rho*e.sig:0); f sgs=sg*3.5f; f tot=sig+sgs+fo; if(n==1)t+=jit*st;
      for(int k=0;k<nh;k++)if(ht[k]>=t&&ht[k]<t+st){for(int c=0;c<3;c++)B[c]+=T*hi[k]*boltc[c]*air(p,t,zz);}
      if(tot>1e-5f){ f ta=1-expf(-tot*st); f tl=0,pr=0; if(sig+sgs>.02f){ static const f L[6]={.05f,.13f,.28f,.55f,1.0f,1.6f}; for(int k=0;k<5;k++){ v3 a={q.x+s.x*L[k],q.y+s.y*L[k],q.z+s.z*L[k]}; Den g=dens(a,k<2?5:k<3?4:3); f c_; f su=surge(a,&c_); tl+=((g.rho>0?g.rho*g.sig:0)+su*5)*(L[k]-pr)*1.15f; pr=L[k]; } }
        v3 a={q.x+s.x*pr,q.y+s.y*pr,q.z+s.z*pr}; tl+=inbox(a)?gl(G1,g1,r1,a,1,0):0; f mu=d.x*s.x+d.y*s.y+d.z*s.z; f fw=cl(mu,0,1); fw=fw*fw*fw; 
        f f1=.215f*expf(-tl)*(1+1.8f*fw)+.105f*expf(-.32f*tl)*(1+.8f*fw)+.030f*expf(-.09f*tl)+.007f*expf(-.022f*tl); f cr=(sig*e.crease+sgs*cs+fo)/(tot+1e-6f); f crs=mix(1,cr,.45f); f ao=.16f+.95f*cr; f ae=air(p,t,zz)*T*ta; f k_=(sig*e.tone+sgs*.95f+fo*.5f)/(tot+1e-6f);
        for(int c=0;c<3;c++){ f al=mix(alb[c],alb[3+c],k_); if(sgs>sig)al=mix(al,.93f,.6f); C[c]+=ae*al*(sunc[c]*f1*crs+gl(G2,g2,r2,q,3,c)*ao); }
        if(nb&&sig>.01f){ f g=0; for(int b=0;b<nb;b++){ const f*P=bolt+b*8; f lx=.5f*(P[0]+P[3])-q.x,ly=.5f*(P[1]+P[4])-q.y,lz=.5f*(P[2]+P[5])-q.z; f r=sqrtf(lx*lx+ly*ly+lz*lz)+.05f; if(r<8){ // the near side of a fold is lit when the flash is in front of it
              f lt=0; { f m=fminf(r*.5f,.30f); v3 a_={q.x+lx/r*m,q.y+ly/r*m,q.z+lz/r*m}; Den g_=dens(a_,4); lt=(g_.rho>0?g_.rho:0)*1.7f; } g+=1.25f*P[7]*expf(-r/2.4f-lt*.7f)/(r*r+.30f)*ss(8.f,5.f,r);} } for(int c=0;c<3;c++)B[c]+=ae*g*boltc[c]*.030f*(.3f+.7f*cr); }
        A+=ae; T*=1-ta; }
      t+=st; }
    f*o=out+((size_t)y*w+x)*4; o[0]=C[0];o[1]=C[1];o[2]=C[2];o[3]=A; if(lit){f*l=lit+((size_t)y*w+x)*3;l[0]=B[0];l[1]=B[1];l[2]=B[2];} (void)gx; }
}
