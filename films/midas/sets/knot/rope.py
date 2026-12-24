"""Turns centre lines into laid rope: three real twisted plies, bark strips, fibres, frayed ends. Attributes for the shader:
uv = (metres along, angle round the ply), groove 0..1, contact 0..1 (pressed against a neighbour), out 0..1 (far from the knot core), cid."""
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
from util import *
from knotsim import resample
def smooth(P,closed,s=1.2):
    return np.stack([gaussian_filter1d(P[:,k],s,mode='wrap' if closed else 'nearest') for k in range(3)],-1)
def fine(P,closed,ds):
    from scipy.interpolate import CubicSpline
    Q=np.r_[P,P[:1]] if closed else P; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1)+1e-7)]; n=int(L[-1]/ds); return CubicSpline(L,Q,bc_type='periodic' if closed else 'natural')(np.linspace(0,L[-1],n,endpoint=not closed)),L[-1]
def frames(P,closed):
    T=(np.roll(P,-1,0)-np.roll(P,1,0)) if closed else np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-12; N=np.zeros_like(P); x=np.cross(T[0],[.3,.5,.81]); N[0]=x/np.linalg.norm(x)
    for i in range(1,len(P)): x=N[i-1]-T[i]*(N[i-1]@T[i]); N[i]=x/np.linalg.norm(x)
    hol=0
    if closed: x=N[-1]-T[0]*(N[-1]@T[0]); x/=np.linalg.norm(x); hol=np.arctan2(np.cross(N[0],x)@T[0],x@N[0])
    return T,N,np.cross(T,N),hol
def ropes(curves,closed,radii,ds=.0022,seg=14,pitch=.047,seed=1,hairs=90000,strips=2600,hero=True,cutn=None,endn=None):
    rng=np.random.default_rng(seed); V=[];F=[];UV=[];GR=[];CID=[];CO=[];OUT=[];base=0; EC=[]; allP=np.concatenate(curves); ids=np.concatenate([np.full(len(c),k) for k,c in enumerate(curves)]); ks=np.concatenate([np.arange(len(c)) for c in curves]); tree=cKDTree(allP); fr=[]; NRM=[];TAN=[]
    R=float(np.median(radii)); th=np.linspace(0,2*np.pi,seg,endpoint=False)
    for k,(c,cl) in enumerate(zip(curves,closed)):
        R=radii[k]; a=.475*R; off=.53*R; pitch=6*R; c=smooth(c,cl); P,L=fine(c,cl,ds); n=len(P); T,N,B,hol=frames(P,cl); s=np.linspace(0,1,n,endpoint=not cl); turns=(round((L/pitch*2*np.pi+hol)/(2*np.pi/3))*(2*np.pi/3)-hol) if cl else L/pitch*2*np.pi; tw=turns*s; own=rng.uniform(.93,1.07)
        e=np.zeros(n) if cl else np.maximum(np.clip(1-s*L/rng.uniform(.02,.045),0,1),np.clip(1-(1-s)*L/rng.uniform(.02,.045),0,1))*(1 if cutn is None else rng.choice([.12,.2,.35,.75],p=[.45,.3,.15,.10]) if endn is None else (rng.choice([.05,.12,.30],p=[.6,.3,.1]) if len(endn[k])<3 else rng.choice([.05,.30,.75,1.],p=[.35,.25,.25,.15]))); lum=1+.05*fbm(np.c_[s*L*30,np.full(n,k*3.1),np.zeros(n)],2)
        for p in range(3):
            ph=tw+p*2*np.pi/3; o2=off*own*(1+e**1.5*rng.uniform(1.2,3.2)); cn=np.cos(ph)[:,None]*N+np.sin(ph)[:,None]*B; C=P+cn*o2[:,None]; tt=np.cross(T,cn)
            sl=L*s; q=np.c_[np.repeat(sl,seg),np.tile(th,n)]; g=np.stack([q[:,0]*70,np.cos(q[:,1]+q[:,0]*60)*1.6+k*5.3,np.sin(q[:,1]+q[:,0]*60)*1.6+p*9.1],-1)
            rr=a*own*np.repeat(lum*(1-.55*e**3),seg)*(1+.16*fbm(g,2,.6,seed)-.17*np.exp(-(pn(np.stack([q[:,0]*16,np.cos(q[:,1]+q[:,0]*60)*2.6+k*3.3,np.sin(q[:,1]+q[:,0]*60)*2.6+p*3],-1),4)/.11)**2)+.05*pn(np.stack([q[:,0]*40,np.cos(q[:,1]+q[:,0]*60)*5+k,np.sin(q[:,1]+q[:,0]*60)*5+p*3],-1),6)); rr=rr.reshape(n,seg)
            co,si=np.cos(th),np.sin(th); X=C[:,None]+rr[...,None]*(co[None,:,None]*cn[:,None]*1.02+si[None,:,None]*tt[:,None]*1.10); fn=[None,None]
            if not cl and cutn is not None:                                     # sheer the last few rings on to the blade's plane
                for q0,sg in((0,-1),(-1,1)):
                    T0=T[q0]*sg; cu_=cutn if endn is None else endn[k][0 if q0==0 else 1] if endn[k][0 if q0==0 else 1] is not None else T0; m_=cu_ if T0@cu_>0 else -cu_; ca=max(T0@m_,.50 if endn is None else .34); e_=m_-T0*(T0@m_); e_/=np.linalg.norm(e_)+1e-9; tn=np.sqrt(1-ca*ca)/ca; di=(s*L if q0==0 else (1-s)*L); fo=np.clip(1-di/(5*R),0,1); off_=((X-P[:,None])@e_)*tn*fo[:,None]; X=X-off_[...,None]*T0; f_=T0+e_*tn; fn[q0]=f_/np.linalg.norm(f_)
            v=X.reshape(-1,3); d=v-np.repeat(P,seg,0); gr=np.linalg.norm(d,axis=1)/R
            f=gridfaces(n,seg,wrap=True,flip=True)
            if cl: # join the last ring to the first ring of the ply it runs into
                sh=round((tw[-1]+(tw[1]-tw[0])+hol)/(2*np.pi/3)); j=np.arange(seg); j1=(j+1)%seg; p2=(p+sh)%3; w0=(p2-p)*n*seg; f=np.r_[f,np.stack([(n-1)*seg+j1,j1+w0,j+w0,(n-1)*seg+j],-1)]
            EC.append(np.zeros(len(v))); V.append(v);F.append(f+base);base+=len(v);UV.append(np.c_[q[:,0]+k*.37+p*1.3,q[:,1]/(2*np.pi)]);GR.append(gr);CID.append(np.full(len(v),rng.random()));TAN.append(np.repeat(T,seg,0));fr.append(k); NRM.append((v-np.repeat(C,seg,0)))
            OUT.append(np.full(len(v),k)); CO.append(np.repeat(np.linspace(0,len(c),n,endpoint=not cl),seg))
            if fn[0] is not None:
                for q0 in(0,-1):                                                # the sliced face of each strand, with its own rim so the edge stays crisp
                    rg_=X[q0]; cc=rg_.mean(0); sc=np.array([1.,.94,.70,.45,.20,.02]); w_=cc+(rg_-cc)[None]*sc[:,None,None]+fn[q0]*np.array([0,.00025,.0004,.0003,.0002,.0002])[:,None,None]+fn[q0]*(rng.normal(size=(6,seg,1))*.00022*(sc<.95)[:,None,None]); w_=w_.reshape(-1,3); g_=gridfaces(6,seg,wrap=True,flip=q0==0); V.append(w_); F.append(g_+base); base+=len(w_); EC.append(np.ones(len(w_))*(1 if endn is None else .28+.32*rng.random())); UV.append(np.c_[np.repeat(sc,seg)*.01,np.tile(th,6)/(2*np.pi)]); GR.append(np.full(len(w_),1.)); CID.append(np.full(len(w_),CID[-1][0])); TAN.append(np.repeat(fn[q0][None],len(w_),0)); NRM.append(np.repeat(fn[q0][None],len(w_),0)); OUT.append(np.full(len(w_),k)); CO.append(np.full(len(w_),0. if q0==0 else len(c)))
    V=np.concatenate(V);F=np.concatenate(F);UV=np.concatenate(UV);GR=np.concatenate(GR);CID=np.concatenate(CID);NRM=np.concatenate(NRM);NRM/=np.linalg.norm(NRM,axis=1)[:,None]+1e-9;TAN=np.concatenate(TAN);K=np.concatenate(OUT);I=np.concatenate(CO); EC=np.concatenate(EC); con0=EC>0
    # contact with neighbours: squash the surface where another cord presses, and remember it for dust and dark
    RV=radii[K]; R=float(max(radii)); con=np.zeros(len(V)); M=np.array([len(c) for c in curves]); push=np.zeros_like(V)
    dd,ii=tree.query(V,k=12,distance_upper_bound=2.2*R)
    for q in range(12):
        ok=ii[:,q]<len(allP); j=np.where(ok,ii[:,q],0); Rj=radii[ids[j]]; di=np.abs(ks[j]-I); di=np.minimum(di,M[K]-di); oth=ok&((ids[j]!=K)|(di>9)); g=np.where(oth,dd[:,q],9); con=np.maximum(con,np.clip(1-(g-Rj*.9)/(Rj*.75),0,1)); ov=np.where(g<Rj*.93,Rj*.93-g,0); push=np.where((ov>np.linalg.norm(push,axis=1))[:,None],(V-allP[j])/(np.where(g>0,g,1)[:,None])*ov[:,None],push)
    V=V+push*.55*(~con0)[:,None]
    vis=(con<.75)&(GR>.72)&~con0; vi=np.where(vis)[0]
    out={'V':V,'F':F,'uv':UV,'groove':np.clip((GR-.45)/.55,0,1),'contact':np.where(con0,0,con),'cid':CID,'endc':EC}
    # stray fibres: rooted in the plies, mostly lying along, some standing up
    def strands(m,npt,l0,l1,lift,curl,sel):
        r=sel[rng.integers(0,len(sel),m)]; p=V[r].copy(); n=NRM[r]; t=TAN[r]*rng.choice([-1,1],m)[:,None]; t=t+np.cross(n,t)*rng.normal(.5,.35,(m,1)); L=rng.uniform(0,1,m)**2.2*(l1-l0)+l0; d=t+n*(rng.random((m,1))**2*lift+.08)+rng.normal(size=(m,3))*.25; d/=np.linalg.norm(d,axis=1)[:,None]; P=[p-n*.0004]; w=rng.normal(size=(m,3))*curl
        for k in range(npt-1): d=d+np.cross(w,d)*(1/npt)*2+rng.normal(size=(m,3))*.10; d[:,2]-=.05; d/=np.linalg.norm(d,axis=1)[:,None]; P.append(P[-1]+d*(L/(npt-1))[:,None])
        return np.stack(P,1),L,r,n
    H=[]; A,_,r1,_=strands(int(hairs*.78),5,.003,.015,.75,1.6,vi); B_,_,r2,_=strands(int(hairs*.22),8,.008,.040,1.5,2.4,vi); out['hair1']=(A,CID[r1]); out['hair2']=(B_,CID[r2])
    S,L,r3,n3=strands(strips,7,.007,.038,.42,.9,vi); wd=np.cross(TAN[r3],n3); wd/=np.linalg.norm(wd,axis=1)[:,None]+1e-9; ww=rng.uniform(.0004,.0017,strips)*rng.random(strips)**.4; x=np.linspace(0,1,7); pr=np.minimum(1,(1-x)*2.5)**.6*np.array(.9)
    s1=S+n3[:,None]*.0002; e=(wd[:,None]*ww[:,None,None])*pr[None,:,None]; sv=np.stack([s1-e,s1+n3[:,None]*ww[:,None,None]*.35,s1+e],2).reshape(-1,3); fb=gridfaces(7,3); out['strip']=(sv,(fb[None]+np.arange(strips)[:,None,None]*21).reshape(-1,4),np.repeat(CID[r3],21),np.stack(np.broadcast_arrays((L[:,None,None]*x[None,:,None]),(np.arange(3)*.12)[None,None]+rng.random((strips,1,1))),-1).reshape(-1,2))
    # frayed ends
    E=[];Er=[]
    for k,(c,cl) in enumerate(zip(curves,closed)):
        if cl: continue
        for q in (0,-1):
            t=(c[q]-c[3 if q==0 else -4]); t/=np.linalg.norm(t)+1e-9; cu=cutn is not None; m=22 if cu else 110; d=t+rng.normal(size=(m,3))*(.42 if cu else .24); d/=np.linalg.norm(d,axis=1)[:,None]; p=c[q]-t*(.004 if cu else .010)+rng.normal(size=(m,3))*R*(.55 if cu else .45); L=rng.uniform(.004,.013,m)*(1+1.2*(rng.random(m)<.10)) if cu else rng.uniform(.014,.036,m); w=rng.normal(size=(m,3))*.45; P=[p]
            for z in range(7): d=d+np.cross(w,d)*.25+rng.normal(size=(m,3))*.07; d/=np.linalg.norm(d,axis=1)[:,None]; P.append(P[-1]+d*(L/7)[:,None])
            E.append(np.stack(P,1)); Er.append(np.full(m,rng.random()))
    if E: out['fray']=(np.concatenate(E),np.concatenate(Er))
    return out
