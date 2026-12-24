"""One sword blow: a flat slanting slice through the upper right third of the knot, just missing the peg.
Under the plane the turns stay where they were, their ends flat on it; what was above slides off and falls to both sides of the yoke;
at 1 the opened turns have dropped away too, so the bare pole shows, a few loops hang on it and the pieces lie on the floor.
get(seed, amt, floor) -> curves, closed, radii, end normals (None = square to the cord), number of curves that hang (the rest lie on the floor)"""
import numpy as np, os, pickle, tempfile
import knotsim as K
from knotsim import ssn
N=np.array([-.045,.457,.883]); N/=np.linalg.norm(N); D=.090                       # the blade's plane: N.p = D, local to the knot
EYE=np.array([1.31,1.02,.525]); EYE/=np.linalg.norm(EYE)                       # the `knot` camera looks into the gap from here
def split(C,cl,rad):
    """-> list of dict(P, closed, r, side, n)"""
    out=[]
    for k,(c,r) in enumerate(zip(C,rad)):
        d=c@N-D; q=np.roll(d,-1); x=np.where(np.sign(d)!=np.sign(q))[0]
        if len(x)<2 or k>=len(C)-8:                                                 # the wraps on pole and yoke are not reached
            out.append(dict(P=c,c=True,r=r,s=0,n=(None,None),k=k)); continue
        n=len(c); e=[c[i]+(c[(i+1)%n]-c[i])*(d[i]/(d[i]-q[i])) for i in x]
        for a in range(len(x)):
            b=(a+1)%len(x); i0,i1=x[a]+1,x[b]+(n if b<=a else 0); idx=np.arange(i0,i1+1)%n; m=len(idx)
            if m<4: continue
            P=np.r_[e[a][None],c[idx],e[b][None]]; s=np.sign((c[idx]@N-D).mean()); P=K.resample(P,.0062,False); out.append(dict(P=P,c=False,r=r,s=s,n=(N,N),k=k))
    return out
def blocks(P,x0=.015,x1=.21,w=.040):
    """how many points of a cord stand between the camera and the bare stretch of the pole"""
    f=lambda q:q-(q@EYE)[...,None]*EYE; a,b=np.array([x0,0,-K.ZP]),np.array([x1,0,-K.ZP]); A,B=f(a),f(b); q=f(P); ab=B-A; t=np.clip((q-A)@ab/(ab@ab),0,1); d=np.linalg.norm(q-A-t[:,None]*ab,axis=1); return int(((d<w)&(P@EYE>(a+(b-a)*t[:,None])@EYE)).sum())
def fly(L,steps,rng):
    """the pieces above the blade: pushed off by the blow, then gravity, sliding on the cut face and off the yoke, to the front and to the back"""
    if not L or steps<1: return
    f=K.Fall([l['P'] for l in L],[l['c'] for l in L],[l['r'] for l in L],.0062,K.capsules(),1.,.8,.95); T=f.T; dt=4.2e-3
    for k,(a,b) in enumerate(zip(T.o[:-1],T.o[1:])):
        P=T.P[a:b]; c=P.mean(0); sx=np.sign(c[0]+.5*c[1]-.02+1e-6); g=1. if L[k]['s']>0 else .35; fr=sx>0; v=(N*rng.uniform(.10,.22)+(np.array([.62,.52,-.10]) if fr else np.array([-.95,-.05,.10]))*rng.uniform(.85,1.45)+rng.normal(size=3)*.09)*g; w=np.array([rng.normal()*.8,sx*rng.uniform(.8,2.6),rng.normal()*1.2])*g; f.V[a:b]=(v+np.cross(w,P-c))*dt
    n=0
    while n<steps:
        m=min(3,steps-n); f.run(m,damp=.996); n+=m; P=T.P; e=P@N-D-T.r*.95; q=(e<0)&(np.linalg.norm(P,axis=1)<.235)&np.array([l['s']>0 for l in L])[T.id]; P[q]-=e[q][:,None]*N
    for l,(a,b) in zip(L,zip(T.o[:-1],T.o[1:])): l['P']=T.P[a:b].copy(); l['n']=(None,None) if steps>34 else l['n']
def face(body,rad,rng):
    """the inside of the knot where the blade went through: short lengths of cord packed between the real ones, all ending on the plane"""
    from scipy.spatial import cKDTree
    B=np.concatenate([l['P'] for l in body]); t=cKDTree(B); u=np.cross([0,0,1.],N); u/=np.linalg.norm(u); v=np.cross(N,u); out=[]; Q=[]; g=np.arange(-.20,.201,.0045); A=np.stack(np.meshgrid(g,g,indexing='ij'),-1).reshape(-1,2); A=A[rng.permutation(len(A))]; tip=np.concatenate([l['P'][[0,-1]] for l in body if l['s']<0])
    for a in A:
        p=N*D+u*a[0]+v*a[1]; r=.0078*rng.uniform(.95,1.2)
        if t.query(p)[0]>.034 or np.hypot(*(a-[0,.0]))>.185 or len(t.query_ball_point(p-N*.02,.045))<9 or np.linalg.norm(tip-p,axis=1).min()<.0150 or (Q and np.linalg.norm(np.array(Q)-p,axis=1).min()<.0160): continue
        d=-N+rng.normal(size=3)*.55; d/=np.linalg.norm(d); w=rng.normal(size=3)*.10; P=p+np.arange(7)[:,None]*.0055*d+np.arange(7)[:,None]**2*.0055*w*.3; bad=0
        for c0,c1,R in K.capsules():
            ab=c1-c0; s=np.clip(((P-c0)@ab)/(ab@ab),0,1); bad|=(np.linalg.norm(P-c0-s[:,None]*ab,axis=1)<R+r*.9)[:4].any()
        if bad or (P@N).max()>D+1e-6: continue
        Q.append(p); out.append(dict(P=P,c=False,r=r,s=-1,n=(N,None),k=-2,stub=1))
    print('ends packed in the cut face',len(out)); return out
def hides(P,R=.17):
    """points of a cord that stand between the camera and the cut face"""
    h=P@N-D; q=P-EYE*(h/(EYE@N))[:,None]-N*D; return int(((h>.003)&(np.linalg.norm(q,axis=1)<R)).sum())
def lay(L,rng,nmax=58):
    """pieces on the stone floor"""
    Q=[]
    for l in L:
        P=l['P']
        if l['c']: P=np.roll(P,-rng.integers(len(P)),0)
        a=0
        while a<len(P):
            m=int(rng.choice([22,34,60,104],p=[.34,.30,.21,.15])); p=P[a:a+m]; a+=m
            if len(p)>=13: Q.append((p,l['r']))
    o=rng.permutation(len(Q))[:nmax]; Q=[Q[i] for i in o]; C=[]
    for k,(p,r) in enumerate(Q):
        p=p-p.mean(0); u,s,vt=np.linalg.svd(p,full_matrices=False); p=p@vt.T; a=rng.uniform(0,6.28); R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]); p=p@R.T; p[:,2]*=.45; near=k<nmax*.6; C.append(p+[.10+rng.normal()*(.13 if near else .34),.12+rng.normal()*(.12 if near else .30),-.96+.012*(k if near else k*.3)])
    f=K.Fall(C,[False]*len(C),[r for _,r in Q],.0062,[],1.,.25,.35); f.run(150,damp=.94); return [dict(P=p,c=False,r=r,s=2,n=(None,None,1),k=-1) for p,(_,r) in zip(f.T.split(),Q)]
def make(seed,amt,floor):
    C,cl,rad=K.get(seed); rng=np.random.default_rng(11); L=split(C,cl,rad); cap=[l for l in L if l['s']>0]; body=[l for l in L if l['s']<=0]
    late=ssn(amt,.55,1.); stub=face(body,rad,rng) if amt<.93 else []
    if late>0: stub=[l for l in stub if blocks(l['P'],-.02,.21,.06)<1]
    #                                                           # how far the opened turns have come undone
    ln=lambda l:len(l['P'])*.0062
    for l in body: l['b']=blocks(l['P']); l['col']=l['k'] in(17,18)
    opened=sorted([l for l in body if not l['col'] and l['b']>1],key=lambda l:-l['b']+(300 if l['s']==0 else 0)); n=int(round(len(opened)*ssn(amt,.45,.98))); gone=opened[:n]; ids=set(map(id,gone)); keep=[l for l in body if id(l) not in ids]
    if late>0:
        for l in keep:
            if l['col']: l['P']=l['P']+[.085*late,0,0]
        f=K.Fall([l['P'] for l in keep],[l['c'] for l in keep],[l['r'] for l in keep],.0062,K.capsules(),1.,.7,.80); T=f.T; free=np.zeros(len(T.P)); g=np.ones(len(T.n))
        for k,(a,b) in enumerate(zip(T.o[:-1],T.o[1:])):
            l=keep[k]; m=b-a
            if l['c']: free[a:b]=.25; g[k]=1+.05*late*(rng.random() if not l['col'] else 1.)
            else: s=np.arange(m)*.0062; e=np.minimum(s,s[::-1]); free[a:b]=1-.75*ssn(e,.10,.30); l['n']=(None,None)
        f.L=f.L*g[T.id[f.e]]; f.run(int(220*late),damp=.93,free=free)
        for l,p in zip(keep,T.split()): l['P']=p
        if amt>.93:                                                               # nothing may hang across the gap
            x=[l for l in keep if not l['col'] and blocks(l['P'],.03,.17,.034)>2]; gone=gone+x; q=set(map(id,x)); keep=[l for l in keep if id(l) not in q]
    st=int(round(130*amt**1.25)); air=[] if amt>.97 else cap+gone
    if air: fly(air,st,rng)
    air=[l for l in air if l['s']<=0 or hides(l['P'])<3]
    low=lay(cap+gone,rng) if floor and amt>.97 else []
    H=keep+stub+air; print('cut: %d cords hang, %d fly, %d on the floor, %d body cords opened'%(len(keep),len(air),len(low),len(gone))); H=H+low; return [l['P'] for l in H],[bool(l['c']) for l in H],np.array([l['r'] for l in H]),[l['n'] for l in H],len(H)-len(low)
def get(seed,amt,floor=False):
    f=os.path.join(tempfile.gettempdir(),'gslash_%d_%.3f_%d_%d.pkl'%(seed,amt,floor and amt>.97,int(os.path.getmtime(__file__)+os.path.getmtime(K.__file__))))
    if not os.path.exists(f): r=make(seed,amt,floor); pickle.dump(r,open(f,'wb'))
    return pickle.load(open(f,'rb'))
