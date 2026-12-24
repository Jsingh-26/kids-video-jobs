"""Cheap 3D noise in numpy for shaping meshes: smooth fractal noise, ridges, and round billows (the cauliflower)."""
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
_T={}
def _tab(seed):
    if seed not in _T:
        r=np.random.default_rng(seed).normal(size=(96,96,96)).astype(np.float32); r=gaussian_filter(r,1.9,mode='wrap'); _T[seed]=r/r.std()
    return _T[seed]
def noise(P,scale,seed=0):
    """P (...,3), one blob is about `scale` wide; roughly unit variance"""
    Q=np.asarray(P,np.float64).reshape(-1,3)/scale*5.+seed*7.31; return map_coordinates(_tab(seed%4),(Q%96).T,order=1,mode='grid-wrap').reshape(np.shape(P)[:-1]).astype(np.float32)
def fbm(P,scale,oct=5,gain=.5,seed=0,lac=2.03): 
    o=0;a=1;n=0
    for i in range(oct): o=o+a*noise(P,scale/lac**i,seed+i); n+=a*a; a*=gain
    return o/np.sqrt(n)
def ridge(P,scale,oct=5,gain=.5,seed=0):
    o=0;a=1;n=0
    for i in range(oct): o=o+a*(1-np.abs(noise(P,scale/2.07**i,seed+i))*1.25); n+=a; a*=gain
    return o/n
def cells(P,c,seed,jit=.95,k=2,var=.35):
    """jittered-grid cells of size c: returns nearest distances (weighted, in units of c) and the id of the nearest"""
    Q=np.asarray(P,np.float64).reshape(-1,3); lo=np.floor(Q.min(0)/c)-2; hi=np.ceil(Q.max(0)/c)+3; g=np.stack(np.meshgrid(*[np.arange(a,b) for a,b in zip(lo,hi)],indexing='ij'),-1).reshape(-1,3)
    r=np.random.default_rng(seed); pts=(g+.5+(r.random(g.shape)-.5)*jit)*c
    # keep only cells near the surface
    keep=cKDTree(Q[::max(1,len(Q)//400000)]).query(pts,distance_upper_bound=2.2*c,workers=2)[0]<np.inf; pts=pts[keep]; w=(r.random(len(pts))-.5)*var
    d,i=cKDTree(pts).query(Q,k=k,workers=2); return d/c-w[i],i,w
def billow(P,c,seed,var=.45):
    """height field of packed round heads, 0 in the creases to ~1 on top"""
    d,i,w=cells(P,c,seed,k=3,var=var); d=np.sort(d,1)[:,0]; return np.sqrt(np.clip(1.02-(d/.82)**2,0.0004,1)).reshape(np.shape(P)[:-1]).astype(np.float32)
def gridnormals(P,wrap=True,sm=0):
    """normals of a (n,m,3) grid; m axis wraps if wrap"""
    if sm: P=np.stack([gaussian_filter(P[...,c],sm,mode=('nearest','wrap' if wrap else 'nearest')) for c in range(3)],-1)
    a=np.gradient(P,axis=0); b=(np.roll(P,-1,1)-np.roll(P,1,1)) if wrap else np.gradient(P,axis=1); n=np.cross(a,b); return (n/(np.linalg.norm(n,axis=-1,keepdims=True)+1e-9)).astype(np.float32)
