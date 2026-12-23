"""Round 3 painted maps (run once, about 90 s): pl_h / pl_a = straw clay plaster (tile 2.4 m, 4096 px), rb_h / rb_a = rubble masonry in mud (tile 3 m, 3072 px).
pl_h grey 16 bit: 0..1 = 0..14 mm. pl_a: R = brightness (0.5 = neutral), G = pale straw, B = dark cavity. rb_h: 0..1 = 0..60 mm, rb_a = colour (sRGB values)."""
import numpy as np, cv2, os
from scipy.spatial import cKDTree
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tex'); f4=np.float32
def spec(N,lo,hi,beta,seed,ang=None,asp=1.):
    """tileable noise: band lo..hi cycles per tile, slope beta; ang/asp stretch it"""
    r=np.random.default_rng(seed); F=np.fft.rfft2(r.standard_normal((N,N)).astype(f4)); fy=np.fft.fftfreq(N)*N; fx=np.fft.rfftfreq(N)*N; X,Y=np.meshgrid(fx,fy)
    if ang is not None: c,s=np.cos(ang),np.sin(ang); u=X*c+Y*s; v=-X*s+Y*c; k=np.sqrt((u*asp)**2+v**2)
    else: k=np.hypot(X,Y)
    H=np.where(k>0,np.maximum(k,1e-3)**(-beta/2),0)*(1/(1+(lo/np.maximum(k,1e-3))**6))*(1/(1+(k/hi)**6)); n=np.fft.irfft2(F*H,s=(N,N)).astype(f4); return (n-n.mean())/n.std()
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def vor(N,n,seed,warp,asp=1.):
    r=np.random.default_rng(seed); P=r.random((n,2))*N; yy,xx=np.mgrid[0:N,0:N].astype(f4); q=np.stack([(xx+warp[0]).ravel()%N,(yy+warp[1]).ravel()%N],1).astype(np.float64); s=np.array([1.,asp]); q=q*s; P=P*s; q[:,1]%=N*asp; t=cKDTree(P,boxsize=[N,N*asp]); d,i=t.query(q,k=2,workers=4); return d[:,0].reshape(N,N).astype(f4),d[:,1].reshape(N,N).astype(f4),i[:,0].reshape(N,N),P
# ------------------------------------------------------------------ plaster
N=4096; mm=N/2400.; R=np.random.default_rng(5)
W=[ss(-.4,.6,spec(N,1,6,2,60+k)) for k in range(4)]; sw=sum(w*spec(N,30,260,2.4,70+k,a,.16) for k,(w,a) in enumerate(zip(W,(.25,1.0,1.9,2.7))))/2.
h=1.5*spec(N,4,1200,3.4,1)+.20*sw+.09*spec(N,150,900,1.5,2)+.05*spec(N,900,2048,0,3); alb=.5+.035*spec(N,3,900,2.2,4)+.035*spec(N,300,2048,1.,5)
# thin skin of the last coat, flaked off in plates with a crisp rim
pn=spec(N,5,900,3.3,8); pl=ss(.42,.455,pn); rim=np.clip(ss(.36,.42,pn)-pl,0,1); h+=-1.9*pl; alb+=-.055*pl+.07*rim; cav=.35*np.clip(ss(.44,.47,pn)*ss(.60,.47,pn),0,1)
# shrinkage cracks, only in places
wp=[13*spec(N,6,70,2.6,20),13*spec(N,6,70,2.6,21)]; d1,d2,_,_=vor(N,420,9,wp); m=ss(.2,1.1,spec(N,1.5,8,2,22)); k1=np.clip(1.25-(d2-d1)*.5/(1.0*mm),0,1)*m; d1,d2,_,_=vor(N,3600,10,[w*.4 for w in wp]); m2=ss(.7,1.5,spec(N,2,12,2,23)); k2=np.clip(1.-(d2-d1)*.5/(.62*mm),0,1)*m2; ck=np.maximum(k1,.7*k2); h-=2.6*ck; cav=np.maximum(cav,ck)
# small stones in the clay, and the holes they left
pb=np.zeros((N,N),f4); pc=np.zeros((N,N),f4)
def stamp(cx,cy,a,b,th,fn):
    e=int(max(a,b)*1.6+3); y,x=np.mgrid[-e:e+1,-e:e+1].astype(f4); fx,fy=cx%1,cy%1; u=((x-fx)*np.cos(th)+(y-fy)*np.sin(th))/a; v=(-(x-fx)*np.sin(th)+(y-fy)*np.cos(th))/b; ph=np.arctan2(v,u); rr=np.hypot(u,v)*(1+.13*np.cos(3*ph+cx)+.10*np.cos(5*ph+cy)); iy=(np.arange(-e,e+1)+int(cy))%N; ix=(np.arange(-e,e+1)+int(cx))%N; fn(np.ix_(iy,ix),rr)
for i in range(5200):
    a=np.clip(R.lognormal(.75,.55),1.1,9)*mm; b=a*R.uniform(.6,1); c=R.normal(0,.10)
    def f(ix,r,a=a,c=c): z=np.sqrt(np.clip(1-r*r,0,1)); h[ix]+=np.where(r<1,z*a/mm*.42,-.5*np.exp(-((r-1.12)/.12)**2)); alb[ix]=np.where(r<1,.5+c+.06*z,alb[ix]); cav[ix]=np.maximum(cav[ix],.55*np.exp(-((r-1.08)/.09)**2))
    stamp(R.random()*N,R.random()*N,a,b,R.uniform(0,3.1),f)
for i in range(3400):
    a=np.clip(R.lognormal(.55,.5),1.,7)*mm; b=a*R.uniform(.55,1)
    def f(ix,r,a=a): z=np.sqrt(np.clip(1-r*r,0,1)); h[ix]-=z*a/mm*.55; cav[ix]=np.maximum(cav[ix],.7*z)
    stamp(R.random()*N,R.random()*N,a,b,R.uniform(0,3.1),f)
# chopped straw lying in the face, and slots where it fell out
st=np.zeros((N,N),np.uint8); sl=np.zeros((N,N),np.uint8)
for k in range(15000):
    c=R.random(2)*N; a=R.uniform(0,np.pi); L=np.clip(R.gamma(3.,6.),6,70)*mm; d=np.array([np.cos(a),np.sin(a)])*L/2; b=R.normal(0,L*.03,2); T=st if k%5<3 else sl; v=int(R.uniform(110,255)); w=1 if R.random()<.45 else 2 if R.random()<.8 else 3
    for dx in((0,) if d[0]+60<c[0]<N-60-d[0] else(-N,0,N)):
        for dy in(-N,0,N) if not 80<c[1]<N-80 else(0,): cv2.polylines(T,[np.int32((np.array([c-d,c+b,c+d])+[dx,dy])*8)],False,v,w,cv2.LINE_AA,3)
st=st.astype(f4)/255; sl=sl.astype(f4)/255; h+=.9*cv2.GaussianBlur(st,(0,0),.7)-1.1*sl; cav=np.maximum(cav,.75*sl)
cv2.imwrite(f'{OUT}/pl_h.png',(np.clip(h/14+.55,0,1)*65535).astype(np.uint16)); cv2.imwrite(f'{OUT}/pl_a.png',(np.clip(np.stack([cav,st,alb],-1),0,1)*255).astype(np.uint8)); print('pl',h.min(),h.max(),h.std())
# ------------------------------------------------------------------ rubble in mud
N=3072; mm=N/3000.; wp=[16*spec(N,8,300,2,30),12*spec(N,8,300,2,31)]; d1,d2,i1,P=vor(N,430,11,wp,1.75); e=(d2-d1)*.5/mm; n=len(P); r=np.random.default_rng(12); gap=r.uniform(5,16,n)[i1]; hh=r.uniform(-7,9,n)[i1]; tl=np.clip(r.normal(0,.05,(n,2)),-.09,.09); yy,xx=np.mgrid[0:N,0:N].astype(f4); dx=((xx-P[i1,0]+N/2)%N-N/2)/mm; dy=((yy-P[i1,1]/1.75+N/2)%N-N/2)/mm
fr=spec(N,20,900,3.2,33); fc=spec(N,12,60,3.,34); face=hh+tl[i1,0]*dx+tl[i1,1]*dy+2.*fr+2.4*np.round(fc*1.2)/1.2+.25*spec(N,200,900,1.5,41); k=ss(0,13,e-gap+2.5*fr); top=face*k; mud=-24+4.5*spec(N,10,900,3.2,35)+.22*spec(N,300,1536,.5,36); z=np.where(k>0,mud+(top-mud)*np.sqrt(k),mud)
pal=np.array([[112,98,82],[132,115,94],[90,82,74],[150,133,108],[104,78,64],[78,74,70],[168,154,130],[121,101,80]],f4); c=pal[r.integers(0,8,n)][i1]*(1+.13*spec(N,8,1200,1.8,37)+.10*spec(N,200,1536,.6,38))[...,None]; mc=np.array([158,130,94],f4)*(1+.10*spec(N,8,1200,1.6,39))[...,None]; q=np.clip(k*1.6,0,1)[...,None]; dust=ss(.2,1.4,spec(N,6,500,2,40))[...,None]*.55; c=c*(1-dust)+mc*dust*1.05; col=mc*(1-q)+c*q; col*=(1-.45*np.clip(1-np.abs(e-gap)/3.,0,1))[...,None]
for i in range(2600):                       # chips pushed in the joints
    cx,cy=r.random(2)*N;
    if k[int(cy),int(cx)]>.05: continue
    a=r.uniform(4,13)*mm; b=a*r.uniform(.5,.9); cc=pal[r.integers(0,8)]*r.uniform(.8,1.15)
    def f(ix,rr,a=a,cc=cc): zz=np.sqrt(np.clip(1-rr*rr,0,1)); z[ix]=np.where(rr<1,np.maximum(z[ix],-20+zz*a*.8),z[ix]); col[ix]=np.where((rr<1)[...,None],cc*(.7+.4*zz[...,None]),col[ix])
    stamp(cx,cy,a,b,r.uniform(0,3.1),f)
cv2.imwrite(f'{OUT}/rb_h.png',(np.clip(z/60+.62,0,1)*65535).astype(np.uint16)); cv2.imwrite(f'{OUT}/rb_a.png',np.clip(col[...,::-1],0,255).astype(np.uint8)); print('rb',z.min(),z.max())
