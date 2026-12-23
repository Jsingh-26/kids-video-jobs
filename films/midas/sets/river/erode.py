"""A mountain worn by running water: uplift against stream-power erosion on a grid, coarse to fine (numpy only)."""
import numpy as np, os, tempfile
from scipy.ndimage import gaussian_filter, zoom, map_coordinates
from util import fbm, ss
def step(z,U,dx,K,m,dt,base,rng,tal):
    n,q=z.shape; N=n*q; I=np.arange(N).reshape(n,q); best=np.zeros((n,q)); rc=I.copy(); L=np.ones((n,q))*dx
    for a in(-1,0,1):
        for b in(-1,0,1):
            if a or b:
                d=dx*(1.41421 if a and b else 1.); zz=np.full((n,q),1e9); s0=slice(max(a,0),n+min(a,0)); s1=slice(max(b,0),q+min(b,0)); t0=slice(max(-a,0),n+min(-a,0)); t1=slice(max(-b,0),q+min(-b,0)); zz[t0,t1]=z[s0,s1]; s=(z-zz)/d*(1+.5*rng.random((n,q))); k=s>best; best[k]=s[k]; J=np.zeros((n,q),int); J[t0,t1]=I[s0,s1]; rc[k]=J[k]; L[k]=d
    rc[base]=I[base]; P=rc.ravel(); own=P==np.arange(N); A=np.full(N,dx*dx); p=P.copy(); w=np.where(own,0.,1.)
    for i in range(12): A=A+np.bincount(p,A*w,N); w=w*w[p]; p=p[p]        # drained area, by pointer doubling
    F=np.where(own,0.,K.ravel()*dt*A**m/L.ravel()); c=(z.ravel()+U.ravel()*dt)/(1+F); c=np.where(base.ravel(),0.,c); b=F/(1+F); p=P.copy()
    for i in range(12): c=c+b*c[p]; b=b*b[p]; p=p[p]
    zn=c.reshape(n,q); zr=zn.ravel()[P].reshape(n,q); zn=np.where(own.reshape(n,q),zn,np.minimum(zn,zr+tal*L)); return zn,A.reshape(n,q)
def mountain(seed=1,H=1900.,W=13000.,D=11000.,n=560,summit=(.47,.60)):
    """returns z (metres, x by y), drained area; front edge is at height 0"""
    f=os.path.join(tempfile.gettempdir(),f'erode_v6_{seed}_{n}_{int(H)}.npz')
    if os.path.exists(f): d=np.load(f); return d['z'].astype(float),d['a'].astype(float)
    rng=np.random.default_rng(seed); z=None
    for N,its in((70,260),(140,160),(280,90),(n,30)):
        nx,ny=N,int(N*D/W); dx=W/N; x,y=np.meshgrid(np.linspace(0,1,nx),np.linspace(0,1,ny),indexing='ij'); u=ss(y,.02,.42)*ss(y,1.0,.78)*(.42+.30*np.exp(-((x-summit[0])/.16)**2)+.10*fbm(x*3,y*3,0,2,seed=seed))*(1+.35*fbm(x*7,y*7,0,4,seed=seed+3)); U=np.clip(u,.012,2)*.016*(.55+.45*ss(np.minimum(x,1-x),0,.2)); base=np.zeros((nx,ny),bool); base[:,0]=base[:,-1]=True
        z=rng.random((nx,ny))*2 if z is None else zoom(z,(nx/z.shape[0],ny/z.shape[1]),order=1)+rng.random((nx,ny))*dx*.02
        Kmap=1.1e-4*(1+.55*fbm(x*9,y*9,0,4,seed=seed+7))                     # harder and softer rock
        for i in range(its): z,A=step(z,U,dx,np.clip(Kmap,3e-5,1),.45,9000.,base,rng,.72); z=gaussian_filter(z,.62*(N/n)**.35)
        print('erode',N,round(z.max()),flush=True)
    dx=W/n; X,Y=np.meshgrid(np.arange(n)*1.,np.arange(z.shape[1])*1.,indexing='ij'); u,v=X*dx/1000,Y*dx/1000; wx=330*fbm(u*.45,v*.45,0,2,seed=31)+110*fbm(u*1.5,v*1.5,0,3,seed=33); wy=330*fbm(u*.45,v*.45,5.,2,seed=35)+110*fbm(u*1.5,v*1.5,5.,3,seed=37); q=[X+wx/dx,Y+wy/dx]; z=map_coordinates(z,q,order=3,mode='nearest'); A=np.exp(map_coordinates(np.log(A),q,order=1,mode='nearest'))   # bend the straight valleys a grid makes
    lo=gaussian_filter(z,11.); z=np.maximum(lo+.62*(z-lo),0)*(.62+.38*np.exp(-(((X/n-summit[0]-.02)/.24)**2)))
    z*=H/z[n//5:-n//5].max(); np.savez_compressed(f,z=z.astype(np.float32),a=np.log10(A).astype(np.float32)); return z,np.log10(A)
if __name__=='__main__':
    z,a=mountain(); g=np.gradient(z,13000/560); s=(-g[0]*.8+g[1]*.4+.6)/np.sqrt(1+g[0]**2+g[1]**2); from PIL import Image; Image.fromarray((np.clip(s.T[::-1],0,1)*255).astype('u1')).save('/tmp/er.png')
    print(z.max(),np.unravel_index(z.argmax(),z.shape),np.degrees(np.arctan(np.percentile(np.hypot(*g),[50,90,99]))))
