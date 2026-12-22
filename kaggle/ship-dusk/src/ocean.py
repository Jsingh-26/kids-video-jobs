"""FFT ocean in numpy: JONSWAP wind sea + a long swell, split in four tiles; sampled anywhere at any time."""
import numpy as np, math
from cfg import *
g=9.81; import os; SPR=float(os.environ.get('SPR','2.5')); SKEW=float(os.environ.get('SKEW','.06'))   # crests sharper than troughs, as in real steep waves
class Tile:
    def __init__(s,L,N,k0,k1,seed,U=7.6,fetch=38e3,swell=None,spread=6.):
        s.L,s.N=L,N; dk=2*math.pi/L; n=np.fft.fftfreq(N,1/N); s.kx,s.ky=np.meshgrid(n*dk,n*dk,indexing='ij'); k=np.hypot(s.kx,s.ky); s.k=k
        kk=np.where(k>0,k,1); w=np.sqrt(g*kk); s.w=w; th=np.arctan2(s.ky,s.kx)
        if swell: # (Hs, wavelength, dir)
            Hs,lam,d=swell; w0=math.sqrt(g*2*math.pi/lam); S=np.exp(-.5*((w-w0)/(.07*w0))**2); D=np.maximum(np.cos((th-d)/1),0)**40
            P=S*D*(k>0); P*= (Hs/4)**2/max(P.sum(),1e-9)
        else:
            wp=22*(g*g/(U*fetch))**(1/3); al=.076*(U*U/(fetch*g))**.22; sg=np.where(w<=wp,.07,.09); r=np.exp(-(w-wp)**2/(2*sg**2*wp**2))
            S=al*g*g/w**5*np.exp(-1.25*(wp/w)**4)*3.3**r
            sp=np.where(w<wp,spread*1.5,spread*np.maximum((w/wp),1)**-1.1+SPR)
            D=np.maximum(np.cos((th-WIND)/2),0)**(2*sp); 
            from scipy.special import gamma
            D*= 2**(2*sp-1)/math.pi*gamma(sp+1)**2/gamma(2*sp+1)
            P=S*D*(.5*g/w)/kk*dk*dk           # S(w)dw -> P(kx,ky)
            lo=1/(1+np.exp(-(np.log(kk)-math.log(k0))*14)) if k0>0 else 1.; hi=1/(1+np.exp((np.log(kk)-math.log(k1))*14))
            P=P*lo*hi*(k>0)
        s.P=P; rng=np.random.default_rng(seed); x=(rng.normal(size=(N,N))+1j*rng.normal(size=(N,N)))/math.sqrt(2)
        s.h0=x*np.sqrt(P); s.var=P.sum(); s.slope=(P*k*k).sum()
    def boost(s,a): s.h0*=a; s.P*=a*a; s.var*=a*a; s.slope*=a*a
    def fields(s,t,chop=1.0):
        # single-direction waves: real part of sum h0 exp(i(k.x - w t)), scaled so variance = P
        h=s.h0*np.exp(-1j*s.w*t)*math.sqrt(2); kk=np.where(s.k>0,s.k,1); f=lambda a:np.real(np.fft.ifft2(a))*s.N*s.N
        z=f(h); dx=-chop*f(-1j*s.kx/kk*h)*-1; dy=-chop*f(-1j*s.ky/kk*h)*-1
        jxx=1+np.real(np.fft.ifft2(-chop*s.kx*s.kx/kk*h))*s.N**2; jyy=1+np.real(np.fft.ifft2(-chop*s.ky*s.ky/kk*h))*s.N**2; jxy=np.real(np.fft.ifft2(-chop*s.kx*s.ky/kk*h))*s.N**2
        return np.stack([dx,dy,z,jxx*jyy-jxy**2],-1).astype(np.float32)
def samp(F,L,x,y):
    N=F.shape[0]; u=(x/L*N)%N; v=(y/L*N)%N; i=np.floor(u).astype(np.int32); j=np.floor(v).astype(np.int32); a=(u-i)[...,None].astype(np.float32); b=(v-j)[...,None].astype(np.float32); i%=N; j%=N; i1=(i+1)%N; j1=(j+1)%N
    return (F[i,j]*(1-a)+F[i1,j]*a)*(1-b)+(F[i,j1]*(1-a)+F[i1,j1]*a)*b
K=2*math.pi
TILES=[Tile(260,256,0,K/14,1), Tile(260,256,0,1e9,2,swell=(.62,42.,WIND+.45)), Tile(67,512,K/14,K/1.6,3), Tile(11.3,512,K/1.6,K/.16,4)]
import os; B=[float(v) for v in os.environ.get('SEA','.8/.8/1.2/1.05/1.0/1.6').split('/')]; [T.boost(b) for T,b in zip(TILES,B)]; CHOP=B[5]   # young, wind-driven chop is steeper than the textbook spectrum at these lengths
LMIN=[14,25,1.6,.16]
RIP=Tile(4.7,1024,K/.16,K/.018,5); RIP.boost(B[4])
def slopes(T,t):
    """dz/dx, dz/dy over one tile, for the ripples too small for the mesh"""
    h=T.h0*np.exp(-1j*np.sqrt(9.81*T.k+7.3e-5*T.k**3)*t)*math.sqrt(2); f=lambda a:np.real(np.fft.ifft2(a)).astype(np.float32)*T.N**2; z=f(h)/math.sqrt(T.var); m=np.clip(1+2*SKEW*z,-.2,2.6); return f(1j*T.kx*h)*m,f(1j*T.ky*h)*m
_n=np.random.default_rng(77).normal(size=(512,512)); _k=np.hypot(*np.meshgrid(np.fft.fftfreq(512,1/512),np.fft.fftfreq(512,1/512)*.45,indexing='ij')); _n=np.real(np.fft.ifft2(np.fft.fft2(_n)*(_k>0)/np.maximum(_k,2)**1.5*np.exp(-(_k/40)**2))); _n=(_n/_n.std()).astype(np.float32)
def PATCH(X,Y): i=np.floor(X/.6).astype(np.int32); j=np.floor(Y/.6).astype(np.int32); a=X/.6-i; b=Y/.6-j; f=lambda p,q:_n[p%512,q%512]; return 1.05+.42*((f(i,j)*(1-a)+f(i+1,j)*a)*(1-b)+(f(i,j+1)*(1-a)+f(i+1,j+1)*a)*b)
def at(t,x,y,fade=None,chop=1.0,which=(0,1,2,3)):
    """displacement (dx,dy,dz) and foam jacobian at rest points given in the moving frame"""
    X=x+V[0]*t; Y=y+V[1]*t; out=None; J=1.
    for n in which:
        s=samp(TILES[n].fields(t,chop),TILES[n].L,X,Y); 
        if n>=2: sg=math.sqrt(TILES[n].var); zz=np.clip(s[...,2],-3*sg,3*sg); s[...,2]+=(SKEW if n==3 else SKEW*.32)*(zz*zz/sg-sg)
        if n==3 and out is not None:      # short waves ride on the crests of the long ones and come in rough and calm patches
            s[...,:3]*=np.clip((1+1.9*out[...,2:3])*PATCH(X,Y)[...,None],.25,2.1)
        if fade is not None: s[...,:3]*=fade[n][...,None]
        out=s[...,:3] if out is None else out+s[...,:3]
        if n!=3: J=J+(s[...,3]-1)
    return out,J
def height_only(t,x,y,which=(0,1,2)):
    d,_=at(t,x,y,which=which,chop=0.); return d[...,2]
if __name__=='__main__':
    for n,T in enumerate(TILES): print(n,'Hs',round(4*math.sqrt(T.var),3),'slope rms',round(math.sqrt(T.slope),3))
    d,J=at(20.,np.linspace(-30,30,400)[:,None]*np.ones((1,400)),np.linspace(20,80,400)[None]*np.ones((400,1))); print('Hs all',4*d[...,2].std(),'J<.4',(J<.4).mean(),(J<.6).mean())
