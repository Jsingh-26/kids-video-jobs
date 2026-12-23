"""The knot as real 3D curves: closed cords woven over and under around pole, yoke and peg, then tightened by a small
rod simulation (curve shortening + strand contact), so nothing passes through anything. Pure numpy/scipy, no bpy.
Local frame: centre of the knot = origin, pole along X (axis z=-ZP), yoke along Y (axis z=+ZY), peg along Z at x=PX."""
import numpy as np, os, tempfile
from scipy.spatial import cKDTree
R0=.0078                      # cord radius
ZP,ZY,PX=.046,.046,.083       # pole axis below, yoke axis above, peg in front of the yoke
RP,RY,RK=.046,.050,.0165      # radii
def rot(ax,a):
    ax=np.asarray(ax,float)/np.linalg.norm(ax); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def resample(P,ds,closed=True):
    Q=np.r_[P,P[:1]] if closed else P; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; n=max(12,int(round(L[-1]/ds))); t=np.linspace(0,L[-1],n,endpoint=not closed); return np.stack([np.interp(t,L,Q[:,k]) for k in range(3)],-1)
def holes(D,Rl):
    """open round windows in the sphere of directions where the arms and the peg come out, without changing any over/under"""
    for ax,rr in (((1,0,-.28),RP),((-1,0,-.28),RP),((0,1,.28),RY),((0,-1,.28),RY),((.5,0,.87),RK),((.5,0,-.87),RK)):
        a=np.array(ax,float); a/=np.linalg.norm(a); t0=np.arcsin(min(.85,(rr+1.3*R0)/Rl)); c=np.clip(D@a,-1,1); th=np.arccos(c); lim=t0*2.4; m=th<lim; th2=np.where(m,t0+th*(lim-t0)/lim,th)
        e=D-c[:,None]*a; e/=np.linalg.norm(e,axis=1)[:,None]+1e-12; D=np.where(m[:,None],np.cos(th2)[:,None]*a+np.sin(th2)[:,None]*e,D)
    return D
def turk(p,q,A,M,rng,n=1600,wob=.10):
    t=np.linspace(0,2*np.pi,n,endpoint=False); la=A*np.sin(q*t+rng.uniform(0,6.28)); lo=p*t
    for k in range(3): la=la+wob*rng.normal()*np.sin((k+1)*t+rng.uniform(0,6.28)); lo=lo+wob*1.6*rng.normal()*np.sin((k+1)*t+rng.uniform(0,6.28))
    return np.stack([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)],-1)@M.T
def wander(rng,n=1600,k=5):
    t=np.linspace(0,2*np.pi,n,endpoint=False); D=np.zeros((n,3))
    for f in range(1,k+1): D+=(rng.normal(size=(1,3))*np.cos(f*t)[:,None]+rng.normal(size=(1,3))*np.sin(f*t)[:,None])*(1. if f>=k-2 else .45)
    D+=.05; return D/np.linalg.norm(D,axis=1)[:,None]
def weave(Ds,rng,flip=.10):
    """find every crossing in the drawing on the sphere and give each cord over, under, over, under..."""
    y=[]; own=[]
    for k,D in enumerate(Ds): d=1.0001-D@np.array([0,.96,.28]); y.append(np.c_[D[:,0]/d,(D[:,2]*.96-D[:,1]*.28)/d]); own+=[k]*len(D)
    own=np.array(own); st=np.r_[0,np.cumsum([len(D) for D in Ds])]; A=np.concatenate(y); B=np.concatenate([np.roll(a,-1,0) for a in y]); idx=np.concatenate([np.arange(len(a)) for a in y]); N=len(A); X=[]
    for i in range(0,N,400):
        a,b=A[i:i+400,None],B[i:i+400,None]; r=b-a; s=(B-A)[None]; q=A[None]-a; cr=r[...,0]*s[...,1]-r[...,1]*s[...,0]+1e-20; t=(q[...,0]*s[...,1]-q[...,1]*s[...,0])/cr; u=(q[...,0]*r[...,1]-q[...,1]*r[...,0])/cr
        I,J=np.where((t>0)&(t<1)&(u>0)&(u<1)); X+=[(i+a_,b_,t[a_,b_],u[a_,b_]) for a_,b_ in zip(I,J) if i+a_<b_-1 and not(own[i+a_]==own[b_] and abs(idx[i+a_]-idx[b_])>=len(Ds[own[b_]])-2)]
    sg={}; per=[[] for _ in Ds]
    for c,(i,j,t,u) in enumerate(X): per[own[i]].append((idx[i]+t,c,0)); per[own[j]].append((idx[j]+u,c,1))
    left=set(range(len(Ds)))
    while left:
        k=max(left,key=lambda k:sum(c in sg for _,c,_ in per[k])); left.remove(k); e=sorted(per[k]); s=1
        for m,(_,c,w) in enumerate(e):
            if c in sg: s=(sg[c] if w==0 else -sg[c])*(-1)**m; break
        for m,(_,c,w) in enumerate(e):
            if c not in sg: v=s*(-1)**m; sg[c]=v if w==0 else -v
    for c in sg:
        if rng.random()<flip: sg[c]*=-1
    H=[]
    for k,D in enumerate(Ds):
        e=sorted(per[k]); n=len(D)
        if len(e)<2: H.append(np.zeros(n)); continue
        x=np.array([a for a,_,_ in e]); v=np.array([sg[c] if w==0 else -sg[c] for _,c,w in e],float); x=np.r_[x[-1]-n,x,x[0]+n]; v=np.r_[v[-1],v,v[0]]; i=np.arange(n); j=np.clip(np.searchsorted(x,i)-1,0,len(x)-2); f=(i-x[j])/(x[j+1]-x[j]+1e-9); f=f*f*(3-2*f); H.append(v[j]*(1-f)+v[j+1]*f)
    return H,len(X)
def shape(D,R,rng_seed):
    s=np.array([1.12,1.26,.98]); P=D*s*R; a=np.array([[3.1,1.2,-2],[1.7,-2.9,2.2],[-2.4,2.6,1.9]]); l=sum(np.sin(D@a[k]*1.3+rng_seed*1.7+k*2) for k in range(3))/3; return P*(1+.07*l)[:,None]
def build(seed=3):
    rng=np.random.default_rng(seed); C=[]; T=[]
    def group(Ds,R,dbl,h=1.12,q=1.):
        Ds=[holes(D,R) for D in Ds]; H,nx=weave(Ds,rng)
        for D,hh,d in zip(Ds,H,dbl):
            P=shape(D,R,seed)+D*(hh*R0*q*h)[:,None]; t=np.roll(P,-1,0)-np.roll(P,1,0); t/=np.linalg.norm(t,axis=1)[:,None]; s=np.cross(D,t); s/=np.linalg.norm(s,axis=1)[:,None]
            for m in range(d): C.append(P+s*(m-(d-1)/2)*2.12*R0*q); T.append(q)
        return nx
    # inner lashing, then two woven shells that also trade places with each other
    x1=group([turk(5,7,1.05,rot((1,0,0),.3),rng),turk(4,5,.9,rot((0,1,0),1.45),rng)],.102,[2,1])
    x2=group([turk(4,7,1.12,rot((.3,1,0),.5),rng),turk(3,5,1.2,rot((1,.2,.1),1.35),rng),wander(rng,k=4)],.126,[2,2,1])
    x3=group([turk(3,7,1.05,rot((1,.4,0),.9),rng),turk(3,5,1.15,rot((.2,1,.3),1.5),rng),wander(rng,k=5)],.158,[2,2,1],1.25,1.16)
    x4=group([wander(rng,k=5),turk(2,5,1.05,rot((1,-.3,.2),1.1),rng),wander(rng,k=3)],.186,[1,2,1],1.3,1.22)
    # collars: the cord also runs out along each arm and comes back over itself
    for ax,s,rr,z0,turns in ((0,1,RP,-ZP,5),(0,-1,RP,-ZP,8),(1,1,RY,ZY,7),(1,-1,RY,ZY,6)):
        for lay in range(2):
            n=1400; t=np.linspace(0,1,n,endpoint=False); a0,a1=.085,(.150+.0166*turns)-(.03*lay); k=turns+3-lay*3; up=t<.72
            x=np.where(up,a0+(a1-a0)*t/.72,a1-(a1-a0)*(t-.72)/.28); ph=2*np.pi*np.where(up,k*t/.72,k+(2 if lay==0 else 1)*(t-.72)/.28)*(1 if lay==0 else -1)+rng.uniform(0,6)
            rad=rr+R0*(1.05+2.1*lay*1.9)+R0*2.1*np.clip(np.minimum((t-.72)/.02,(1-t)/.02),0,1); rad=rad+R0*.3*np.sin(3*ph+lay); o=np.zeros((n,3)); o[:,ax]=s*x; o[:,1-ax]=rad*np.cos(ph); o[:,2]=z0+rad*np.sin(ph); C.append(o); T.append(.94)
    return C,(x1,x2,x3,x4),np.array(T)*R0
class Sim:
    def __init__(s,C,ds=.0062,closed=None,rad=None):
        s.ds=ds; s.rad=np.full(len(C),R0) if rad is None else np.asarray(rad); s.closed=closed or [True]*len(C); s.set([resample(c,ds,k) for c,k in zip(C,s.closed)])
    def set(s,C):
        s.C=C; s.P=np.concatenate(C); s.n=np.array([len(c) for c in C]); s.o=np.r_[0,np.cumsum(s.n)]; s.id=np.repeat(np.arange(len(C)),s.n); s.k=np.concatenate([np.arange(m) for m in s.n]); N=len(s.P); i=np.arange(N); s.nx=i+1; s.pv=i-1; e=s.o[1:]-1; b=s.o[:-1]; cl=np.array(s.closed); s.nx[e]=np.where(cl,b,e); s.pv[b]=np.where(cl,e,b); s.end=np.zeros(N,bool); s.end[e[~cl]]=1; s.end[b[~cl]]=1; s.r=s.rad[s.id]; s.pairs=None
    def split(s): return [s.P[a:b] for a,b in zip(s.o[:-1],s.o[1:])]
    def refresh(s): s.set([resample(c,s.ds,k) for c,k in zip(s.split(),s.closed)])
    def near(s):
        p=cKDTree(s.P).query_pairs(2.5*s.rad.max(),output_type='ndarray'); i,j=p.T; d=np.abs(s.k[i]-s.k[j]); n=s.n[s.id[i]]; d=np.where(np.array(s.closed)[s.id[i]],np.minimum(d,n-d),d); ok=(s.id[i]!=s.id[j])|(d>7); s.pairs=p[ok]
    def step(s,ten=.25,pull=0.,col=.5,squash=.95,every=4,it=0,peg=True,F=None,bend=0):
        P=s.P; L=(P[s.nx]+P[s.pv])*.5-P; L[s.end]=0; P=P+ten*L
        if bend: L2=(L[s.nx]+L[s.pv])*.5-L; P=P-bend*L2
        if pull: P=P-pull*P/(np.linalg.norm(P,axis=1)[:,None]+.02)
        if F is not None: P=P+F
        if s.pairs is None or it%every==0: s.P=P; s.near()
        i,j=s.pairs.T; d=P[i]-P[j]; l=np.linalg.norm(d,axis=1)+1e-9; q=(s.r[i]+s.r[j])*squash-l; m=q>0; i,j,d,q,l=i[m],j[m],d[m],q[m],l[m]; w=d*(q/l*col)[:,None]; N=len(P); D=np.stack([np.bincount(i,w[:,k],N)-np.bincount(j,w[:,k],N) for k in range(3)],-1); c=np.bincount(i,minlength=N)+np.bincount(j,minlength=N); P=P+D/np.maximum(1,c*.45)[:,None]; s.pen=q.max() if len(q) else 0
        s.P=s.solid(P,peg)
    def solid(s,P,peg=True):
        P=P.copy()
        for ax,c,rr in ((0,(None,0,-ZP),RP),(1,(0,None,ZY),RY)):
            o=1-ax; a=P[:,o]-0; b=P[:,2]-c[2]; l=np.hypot(a,b)+1e-9; q=rr+s.r*.94-l; m=q>0; P[m,o]+=a[m]/l[m]*q[m]; P[m,2]+=b[m]/l[m]*q[m]
        if peg: a=P[:,0]-PX; b=P[:,1]; l=np.hypot(a,b)+1e-9; q=RK+s.r*.94-l; m=q>0; P[m,0]+=a[m]/l[m]*q[m]; P[m,1]+=b[m]/l[m]*q[m]
        return P
def tighten(seed=3,n1=50,n2=110,n3=90,ten=.33,log=print):
    C,nx,rad=build(seed); S=Sim(C,rad=rad); 
    if log: log('crossings',nx,'points',len(S.P),'length m',round(len(S.P)*S.ds,1))
    for i in range(n1): S.step(.10,0,.5,1.0,2,i)
    for i in range(n2):
        S.step(ten,.00012,.5,.97,3,i)
        if i%40==39: S.refresh()
    S.refresh()
    for i in range(n3): S.step(.06,0,.5,.955,2,i)
    if log: log('length after',round(len(S.P)*S.ds,1),'overlap mm',round(S.pen*1e3,2),'extent',S.P.min(0).round(3),S.P.max(0).round(3))
    return S
CUTN=np.array([.20,.86,.45]); CUTN/=np.linalg.norm(CUTN); CUTP=np.array([.0,.090,.05])      # the sword's plane, just right of the peg: its sliced face looks at the `knot` camera and into the sun
YDROP=dict(c=np.array([.17,-.645,-.475]),d=np.array([.02,.792,.610]))                                                        # where the yoke lies in the `loose` state: leaning on the pole, one horn on the floor
class Fall:
    """position based rope: length kept, some stiffness with the old curl in it, strand contact, friction on wood and stone"""
    def __init__(s,C,closed,rad,ds,caps,grow=1.,stiff=.5,curl=.6):
        s.T=T=Sim(C,ds=ds,closed=closed,rad=rad); N=len(T.P); i=np.arange(N); s.V=np.zeros((N,3)); s.caps=caps; s.e=np.where(T.nx!=i)[0]; s.L=np.linalg.norm(T.P[T.nx[s.e]]-T.P[s.e],axis=1)*grow; s.ch=[]
        for h in(3,7,15):
            j=i.copy()
            for _ in range(h): j=np.where(j>=0,np.where(T.nx[j]!=j,T.nx[j],-1),-1); 
            k=np.where(j>=0)[0]; j=j[k]; l=np.linalg.norm(T.P[j]-T.P[k],axis=1); arc=h*ds*grow; s.ch.append((k,j,l*curl+arc*(1-curl)*.97,stiff))
    def con(s,P,i,j,L,k,lo=False):
        d=P[j]-P[i]; l=np.linalg.norm(d,axis=1)+1e-9; q=(l-L)*.5*k
        if lo: q=np.minimum(q,0)
        w=d*(q/l)[:,None]; N=len(P); return P+(np.stack([np.bincount(i,w[:,c],N)-np.bincount(j,w[:,c],N) for c in range(3)],-1))
    def wood(s,P,V=None):
        r=s.T.r
        for a,b,R in s.caps:
            ab=b-a; t=np.clip(((P-a)@ab)/(ab@ab),0,1); d=P-a-t[:,None]*ab; l=np.linalg.norm(d,axis=1)+1e-9; q=R+r*.94-l; m=q>0; P[m]+=d[m]/l[m][:,None]*q[m][:,None]
            if V is not None: V[m]*=.55
        z=-1.012+r*.9; m=P[:,2]<z; P[m,2]=z[m]
        if V is not None: V[m]*=[.35,.35,0]
        return P
    def run(s,n,g=1.7e-4,damp=.988,free=None,it=4,short=None,push=None):
        T=s.T
        for k in range(n):
            P0=T.P.copy(); L_=s.L if short is None else s.L*(1-short[s.e]*min(1,(k+1)/22.)); 
            if push is not None: s.V+=push*max(0,1-k/45.)
            s.V*=damp if free is None else np.where(free>0,damp,.80)[:,None]; s.V[:,2]-=g*(1 if free is None else .15+.85*free); sp=np.linalg.norm(s.V,axis=1); s.V*=np.minimum(1,.007/(sp+1e-9))[:,None]; P=T.P+s.V
            if k%3==0 or T.pairs is None: T.P=P; T.near()
            i,j=T.pairs.T; R=(T.r[i]+T.r[j])*.955
            for _ in range(it):
                P=s.con(P,s.e,T.nx[s.e],L_,.95)
                for ch in s.ch: P=s.con(P,ch[0],ch[1],ch[2],ch[3]*.35,True)
                d=P[i]-P[j]; l=np.linalg.norm(d,axis=1)+1e-9; m=l<R; ii,jj=i[m],j[m]; w=d[m]*((R[m]-l[m])/l[m]*.5)[:,None]; N=len(P); D=np.stack([np.bincount(ii,w[:,c],N)-np.bincount(jj,w[:,c],N) for c in range(3)],-1); cn=np.bincount(ii,minlength=N)+np.bincount(jj,minlength=N); P=P+D/np.maximum(1,cn*.45)[:,None]; P=s.wood(P)
            s.V=P-P0; s.V[cn>0]*=.86; s.wood(P,s.V); T.P=P
def capsules(yoke=True,peg=True,drop=False):
    c=[(np.array([-1.2,0,-ZP]),np.array([.445,0,-ZP]),RP)]
    if drop: q=YDROP; c.append((q['c']-q['d']*.78,q['c']+q['d']*.78,.050))
    elif yoke: c.append((np.array([0,-.8,ZY]),np.array([0,.8,ZY]),RY))
    if peg: c.append((np.array([PX,0,-.25]),np.array([PX,0,.30]),RK))
    return c
def cut(S,amt,seed=5):
    """one clean blow on a slanting plane, down to the wood. The parted cords jump a little, then unroll and sag to both sides. amt = time"""
    rad=[]; rng=np.random.default_rng(seed); out=[]; cl=[]
    for c,rc in zip(S.split(),S.rad):
        d=(c-CUTP)@CUTN; ok=(c[:,2]>-.15+.30*np.clip(-c[:,0]-.05,0,1)*5)&~((np.abs(c[:,0])<.056)&(c[:,2]<.092)); x=np.where((np.sign(d)!=np.sign(np.roll(d,-1)))&ok)[0]
        if not len(x): out.append(c); cl.append(True); rad.append(rc); continue
        c=np.roll(c,-(x[0]+1),0); m=sorted(set(((x-x[0]-1)%len(c)+1).tolist())); m=[0]+[v for v in m if v<len(c)]+[len(c)]
        for a,b in zip(m[:-1],m[1:]):
            if b-a>=7 and not(((c[[a,b-1]]-CUTP)@CUTN).mean()>0 and rng.random()<.95*ssn(amt,.20,.90)): out.append(c[a:b]); cl.append(False); rad.append(rc)      # turns on the open side that have unrolled and dropped away
    f=Fall(out,cl,rad,S.ds,capsules(),1.,.95,.45); T=f.T; sh=np.zeros(len(T.P)); w=np.zeros(len(T.P)); free=np.zeros(len(T.P)); gone=np.zeros(len(T.P))
    for k,(a,b) in enumerate(zip(T.o[:-1],T.o[1:])):
        if cl[k]: continue
        s=np.arange(b-a)*T.ds; e=np.minimum(s,s[::-1]); right=((T.P[[a,b-1]]-CUTP)@CUTN).mean()>0; w[a:b]=np.clip(1-e/rng.uniform(.05,.10),0,1)*rng.uniform(.35,1.25); slip=right or rng.random()<.12; free[a:b]=(1-ssn(e,.30,.60)) if slip else .10*(e<.05); sh[a:b]=(rng.uniform(.30,.58) if slip else rng.uniform(.0,.10))*np.clip(1-e/.13,0,1)**.5; w[a:b]*=1 if slip else .04; gone[a:b]=slip
    d=(T.P-CUTP)@CUTN; o=T.P/(np.linalg.norm(T.P,axis=1)[:,None]+1e-6); up=np.clip(np.linalg.norm(T.P,axis=1)/.16,0,1)[:,None]; push=(np.sign(d)[:,None]*(CUTN+[0,.35,-.35])*.00125*np.exp(-np.abs(d)/.14)[:,None]+(o*.00050+rng.normal(size=(len(T.n),3))[T.id]*.00020)*up)*w[:,None]; f.run(max(3,int(round(260*amt**1.6))),damp=.905,free=free,short=sh,push=push); return T
def ssn(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def loose(S,amt=1.):
    """the peg is out and the yoke has slipped away: every cord is whole, but slack"""
    f=Fall(S.split(),list(S.closed),S.rad,S.ds,capsules(False,False,True),1.02,.90,.86); f.T.P=f.wood(f.T.P); f.run(int(330*amt),damp=.90); return f.T
def get(seed=3,cutamt=0.,slack=0.):
    f=os.path.join(tempfile.gettempdir(),f'gknot_{seed}_{cutamt:.3f}_{slack:.2f}_{int(os.path.getmtime(__file__))}.npz')
    if os.path.exists(f): z=np.load(f); o=z['o']; return [z['P'][a:b] for a,b in zip(o[:-1],o[1:])],list(z['c']),z['r']
    if cutamt>0 or slack>0:
        C,c,r=get(seed); S=Sim(C,closed=c,rad=r); S=cut(S,cutamt) if cutamt>0 else loose(S,slack)
    else: S=tighten(seed)
    np.savez(f,P=S.P,o=S.o,c=np.array(S.closed),r=S.rad); return S.split(),list(S.closed),S.rad
if __name__=='__main__':
    import time; t=time.time(); S=tighten(); print('sec',time.time()-t); t=time.time(); T=cut(S,1.); print('cut',len(T.n),T.P.min(0),T.P.max(0),time.time()-t)
