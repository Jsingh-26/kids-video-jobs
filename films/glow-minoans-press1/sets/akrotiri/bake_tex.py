"""Paints the tileable detail textures with numpy (run once). Heights are 16-bit PNG, 0..1."""
import numpy as np, cv2, os
from scipy.spatial import cKDTree
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tex'); os.makedirs(OUT,exist_ok=True)
N=3072
rng=np.random.default_rng(7)
fy=np.fft.fftfreq(N)[:,None]*N; fx=np.fft.rfftfreq(N)[None,:]*N
def spec(beta,lo,hi,seed,ax=1.,ay=1.):
    r=np.random.default_rng(seed); f=np.sqrt((fx*ax)**2+(fy*ay)**2)+1e-6
    a=f**(-beta)*np.exp(-(f/hi)**2)*(1-np.exp(-(f/lo)**2))
    n=np.fft.rfft2(r.standard_normal((N,N)).astype(np.float32))
    o=np.fft.irfft2(n*a,s=(N,N)); o-=o.mean(); return (o/o.std()).astype(np.float32)
def norm(a,p=.05):
    lo,hi=np.percentile(a[::4,::4],[p,100-p]); return np.clip((a-lo)/(hi-lo),0,1)
def save16(n,a): cv2.imwrite(f'{OUT}/{n}.png',(np.clip(a,0,1)*65535).astype(np.uint16))
def save8(n,a): cv2.imwrite(f'{OUT}/{n}.png',(np.clip(a,0,1)*255).astype(np.uint8))
def cells(npt,seed,warp,wa):
    """tileable voronoi edge distance (px) with domain warp"""
    r=np.random.default_rng(seed); p=r.random((npt,2))*N
    P=np.concatenate([p+[i*N,j*N] for i in(-1,0,1) for j in(-1,0,1)]); t=cKDTree(P)
    M=N//2; g=(np.stack(np.meshgrid(np.arange(M),np.arange(M)),-1)*2.).reshape(-1,2)
    w0=cv2.resize(warp[0],(M,M),interpolation=cv2.INTER_AREA).ravel(); w1=cv2.resize(warp[1],(M,M),interpolation=cv2.INTER_AREA).ravel()
    q=g+np.stack([w0,w1],-1)*wa
    d,i=t.query(q,k=2,workers=2)
    a=P[i[:,0]];b=P[i[:,1]]; e=np.abs(((a+b)/2-q)*(b-a)).sum(1)*0+np.abs((((a+b)/2-q)*(b-a)).sum(1))/np.maximum(np.linalg.norm(b-a,axis=1),1e-3)
    idx=(i[:,0]%npt).reshape(M,M)
    return cv2.resize(e.reshape(M,M).astype(np.float32),(N,N)),idx
def wrapline(img,p0,p1,v,th):
    for dx in(-N,0,N):
        for dy in(-N,0,N):
            a=(p0[0]+dx,p0[1]+dy);b=(p1[0]+dx,p1[1]+dy)
            if max(a[0],b[0])<0 or min(a[0],b[0])>N or max(a[1],b[1])<0 or min(a[1],b[1])>N: continue
            cv2.line(img,(int(a[0]*8),int(a[1]*8)),(int(b[0]*8),int(b[1]*8)),float(v),th,cv2.LINE_AA,3)
W=[spec(1.6,2,60,11),spec(1.6,2,60,12)]
Wf=[spec(1.2,8,400,13),spec(1.2,8,400,14)]
# ---- clay plaster with straw, tile = 3 m (1 px ~ 1 mm)
grit=spec(.35,60,900,21); lump=spec(1.5,3,60,22); mid=spec(1.1,15,250,23)
smear=np.zeros((N,N),np.float32)          # hand and trowel sweeps: short overlapping arcs
for k in range(2600):
    c=rng.random(2)*N; a=rng.normal(.15,.7); L=rng.uniform(60,320); w=int(rng.uniform(10,46)); v=rng.normal(0,1)
    d=np.array([np.cos(a),np.sin(a)])*L/2; wrapline(smear,c-d,c+d,v,w)
smear=cv2.GaussianBlur(np.tile(smear,(1,1)),(0,0),3.2,borderType=cv2.BORDER_WRAP if False else cv2.BORDER_REFLECT)
straw=np.zeros((N,N),np.float32); pit=np.zeros((N,N),np.float32)
for k in range(15000):
    c=rng.random(2)*N; a=rng.normal(0,1.1); L=rng.gamma(3,7); d=np.array([np.cos(a),np.sin(a)])*L/2
    (wrapline(straw,c-d,c+d,rng.uniform(.5,1),1 if rng.random()<.75 else 2) if rng.random()<.6 else wrapline(pit,c-d,c+d,rng.uniform(.5,1),2))
e1,_=cells(420,31,Wf,9); e2,_=cells(4200,32,Wf,5)
zone=norm(spec(1.6,2,14,33)); zone2=norm(spec(1.6,2,14,34))
crack=np.exp(-(e1/1.6)**2)*np.clip((zone-.5)*4,0,1)+.6*np.exp(-(e2/1.2)**2)*np.clip((zone2-.62)*4,0,1)
h=.5+.035*grit+.07*lump+.05*mid+.06*smear/ (smear.std()+1e-6)*.7+.09*straw-.13*pit-.3*crack
save16('clay_h',norm(h,.01))
alb=.5+.05*grit+.05*mid+.07*lump+.26*straw-.16*pit-.3*crack+.04*smear/(smear.std()+1e-6)
save8('clay_a',np.clip(alb,0,1))
# ---- fine lime plaster, tile = 2.5 m
grit=spec(.3,200,1400,41); lump=spec(1.7,3,40,42); mid=spec(1.3,12,160,43)
tro=np.zeros((N,N),np.float32)
for k in range(1500):
    c=rng.random(2)*N; a=rng.normal(.5,.9); L=rng.uniform(120,560); w=int(rng.uniform(30,110)); v=rng.normal(0,1)
    d=np.array([np.cos(a),np.sin(a)])*L/2; n_=np.array([-d[1],d[0]])*.12
    wrapline(tro,c-d,c+n_,v,w); wrapline(tro,c+n_,c+d,v,w)
tro=cv2.GaussianBlur(tro,(0,0),2.2); tro/=tro.std()
brush=spec(.5,20,700,44,ax=.12,ay=1.)
e1,_=cells(150,51,W,30); e2,_=cells(2600,52,Wf,5); zone=norm(spec(1.6,2,10,53)); zone2=norm(spec(1.6,2,14,54))
crack=np.exp(-(e1/1.3)**2)*np.clip((zone-.45)*4,0,1)+.6*np.exp(-(e2/1.)**2)*np.clip((zone2-.66)*5,0,1)
pits=np.clip(spec(.4,60,700,55)-2.6,0,1)
chip=np.clip((norm(spec(1.3,6,200,56))-.86)*14,0,1)
h=.5+.012*grit+.07*lump+.04*mid+.035*tro+.012*brush-.3*crack-.25*pits-.12*chip
save16('lime_h',norm(h,.01))
stain=norm(spec(1.5,2,60,57)); 
alb=.62+.02*grit+.05*mid+.05*(stain-.5)*2+.02*tro+.015*brush-.35*crack-.2*pits-.16*chip
save8('lime_a',alb)
# ---- stone, tile = 1.5 m : pocks, flakes, veins
grit=spec(.3,120,1200,61); lump=spec(1.2,4,300,62); rid=1-np.abs(spec(1.3,4,120,63)); rid2=1-np.abs(spec(1.2,10,300,64))
pk=np.clip(spec(.7,25,260,65)-1.35,0,2); flake=np.floor(norm(spec(1.4,3,90,66))*9)/9
h=.5+.03*grit+.08*lump+.05*rid+.04*rid2-.12*pk+.5*cv2.GaussianBlur(flake.astype(np.float32),(0,0),1.5)
save16('stone_h',norm(h,.01))
alb=.5+.05*grit+.09*lump+.03*rid2-.16*pk+.1*spec(1.6,3,60,67)
save8('stone_a',alb)
# ---- timber, tile = 1.2 m, grain along X
g1=spec(.75,6,1400,71,ax=9.,ay=.5); g2=spec(.8,30,1400,72,ax=14.,ay=.6); 
r=norm(spec(1.6,2,30,73,ax=4.,ay=1.)); rings=np.sin(r*70)
ck=np.clip(np.abs(spec(1.0,8,500,74,ax=16.,ay=.8))*-1+.05,0,.05)/.05*np.clip((norm(spec(1.6,2,14,75))-.5)*5,0,1)
save16('wood_h',norm(.5+.05*g1+.04*g2+.05*rings-.35*ck,.01)); save8('wood_a',.5+.09*g1+.07*g2+.05*rings-.3*ck)
print('ok')
