"""Geometry helpers: everything is numpy arrays -> Blender meshes. V=(n,3), F=list of quads/tris, A=dict of vertex attributes."""
import bpy, numpy as np, math, hashlib, os
from scipy.spatial import cKDTree
HERE=os.path.dirname(os.path.abspath(__file__)); CACHE=os.environ.get('AK_CACHE',os.path.join('/tmp','ak_cache')); os.makedirs(CACHE,exist_ok=True)
_src=hashlib.md5(open(os.path.join(HERE,'geo.py'),'rb').read()).hexdigest()
def cached(key,fn):
    k=hashlib.md5((_src+repr(key)).encode()).hexdigest(); p=f'{CACHE}/{k}.npz'
    if os.path.exists(p):
        try:
            z=np.load(p); return z['V'],z['F'],{n[2:]:z[n] for n in z.files if n.startswith('a_')}
        except Exception: pass
    V,F,A=fn(); np.savez(p+'.tmp.npz',V=V,F=F,**{'a_'+n:v for n,v in A.items()}); os.replace(p+'.tmp.npz',p); return V,F,A
# ---------------------------------------------------------------- noise
def _h(ix,iy,iz,s):
    n=(ix*374761393+iy*668265263+iz*2147483647+s*974711)&0xffffffff
    n=((n^(n>>13))*1274126177)&0xffffffff; n=((n^(n>>16))*2246822519)&0xffffffff
    return ((n^(n>>15))&0xffffff).astype(np.float32)/0x7fffff-1
def vnoise(p,s=0):
    p=np.asarray(p,np.float64); i=np.floor(p).astype(np.int64); f=(p-i).astype(np.float32); f=f*f*f*(f*(f*6-15)+10)
    x,y,z=i.T; u,v,w=f.T; r=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): r=r+_h(x+a,y+b,z+c,s)*(u if a else 1-u)*(v if b else 1-v)*(w if c else 1-w)
    return r
def fbm(p,f=1.,o=4,s=0,g=.5):
    p=np.asarray(p); r=0;a=1;t=0
    for k in range(o): r=r+a*vnoise(p*f+k*17.3,s+k*13); t+=a; a*=g; f*=2.03
    return r/t
def sstep(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
# ---------------------------------------------------------------- mesh plumbing
def tri2q(F):
    F=np.asarray(F,np.int64)
    return np.concatenate([F,-np.ones((len(F),1),np.int64)],1) if F.shape[1]==3 else F
def join(parts):
    Vs,Fs,As=[],[],{}; n=0; keys=set().union(*[p[2].keys() for p in parts])
    for V,F,A in parts:
        F=tri2q(F); Fs.append(np.where(F>=0,F+n,-1)); Vs.append(V); n+=len(V)
        for k in keys: As.setdefault(k,[]).append(np.asarray(A[k],np.float32) if k in A else np.zeros((len(V),3) if k=='tc' else len(V),np.float32))
    return np.concatenate(Vs),np.concatenate(Fs),{k:np.concatenate(v) for k,v in As.items()}
def rotz(V,a,o=(0,0,0)): c,s=math.cos(a),math.sin(a); return V@np.array([[c,s,0],[-s,c,0],[0,0,1]])+np.array(o)
def rot(V,ax,a):
    c,s=math.cos(a),math.sin(a); M={'x':[[1,0,0],[0,c,s],[0,-s,c]],'y':[[c,0,-s],[0,1,0],[s,0,c]],'z':[[c,s,0],[-s,c,0],[0,0,1]]}[ax]; return V@np.array(M)
def rrot(V,rng,amt=math.pi):
    for ax in'xyz': V=rot(V,ax,rng.uniform(-amt,amt))
    return V
def mesh(name,V,F,A=None,mat=None,smooth=True,coll=None,loc=(0,0,0),rz=0):
    F=tri2q(F); me=bpy.data.meshes.new(name); m=F>=0; cnt=m.sum(1)
    me.vertices.add(len(V)); me.vertices.foreach_set('co',np.asarray(V,np.float32).ravel())
    me.loops.add(int(cnt.sum())); me.loops.foreach_set('vertex_index',F[m].astype(np.int32))
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.concatenate([[0],np.cumsum(cnt)[:-1]]).astype(np.int32))
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    me.update(calc_edges=True)
    for k,v in (A or {}).items():
        v=np.asarray(v,np.float32)
        if v.ndim==2: a=me.attributes.new(k,'FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',v.ravel())
        else: a=me.attributes.new(k,'FLOAT','POINT'); a.data.foreach_set('value',v)
    if mat: me.materials.append(mat)
    ob=bpy.data.objects.new(name,me); ob.location=loc; ob.rotation_euler[2]=rz
    (coll or bpy.context.scene.collection).objects.link(ob); return ob
def grid_faces(nu,nv,wu=False,wv=False,off=0):
    U=np.arange(nu if wu else nu-1);W=np.arange(nv if wv else nv-1); u,v=np.meshgrid(U,W,indexing='ij'); u2=(u+1)%nu;v2=(v+1)%nv
    return np.stack([u*nv+v,u2*nv+v,u2*nv+v2,u*nv+v2],-1).reshape(-1,4)+off
# ---------------------------------------------------------------- box CSG -> voxel remesh -> weathering
def csg(add,sub):
    B=np.array(add+sub,float).reshape(-1,6); C=[np.unique(np.round(B[:,2*a:2*a+2].ravel(),4)) for a in range(3)]
    m=[(c[1:]+c[:-1])/2 for c in C]; X,Y,Z=np.meshgrid(*m,indexing='ij'); O=np.zeros(X.shape,bool)
    I=lambda b:(X>b[0])&(X<b[1])&(Y>b[2])&(Y<b[3])&(Z>b[4])&(Z<b[5])
    for b in add:O|=I(b)
    for b in sub:O&=~I(b)
    P=np.pad(O,1); n=[len(c) for c in C]; idx=lambda i,j,k:(i*n[1]+j)*n[2]+k
    gx,gy,gz=np.meshgrid(*C,indexing='ij'); V=np.stack([gx,gy,gz],-1).reshape(-1,3); F=[]
    for ax in range(3):
        for sg in(0,1):
            Q=O&~np.roll(P,-1 if sg else 1,ax)[1:-1,1:-1,1:-1]; i=np.argwhere(Q)
            if not len(i): continue
            a1,a2=[(1,2),(2,0),(0,1)][ax]; b=i.copy(); b[:,ax]+=sg; c=[b.copy() for _ in range(4)]
            c[1][:,a1]+=1; c[2][:,a1]+=1; c[2][:,a2]+=1; c[3][:,a2]+=1
            q=np.stack([idx(*t.T) for t in c],1); F.append(q if sg else q[:,::-1])
    F=np.concatenate(F); u,inv=np.unique(F,return_inverse=True); return V[u],inv.reshape(F.shape)
def remesh(V,F,vox):
    ob=mesh('tmp',V,F,smooth=False); m=ob.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox; m.adaptivity=0
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); e=ob.evaluated_get(dg); me=e.to_mesh()
    V=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',V); L=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',L)
    F=L.reshape(-1,4).astype(np.int64); e.to_mesh_clear(); d=ob.data; bpy.data.objects.remove(ob); bpy.data.meshes.remove(d); return V.reshape(-1,3).astype(np.float64),F
def edges(F): E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]); return np.concatenate([E,E[:,::-1]])
def lap(V,E,n,k=.5):
    c=np.maximum(np.bincount(E[:,0],minlength=len(V)),1)[:,None]
    for _ in range(n): V=V+k*(np.stack([np.bincount(E[:,0],V[E[:,1],a],len(V)) for a in range(V.shape[1])],1)/c-V)
    return V
def normals(V,F):
    q=F[:,3]>=0 if F.shape[1]==4 else None; n=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3 if q is not None and q.all() else 1]]-V[F[:,1 if q is not None and q.all() else 0]])
    N=np.stack([sum(np.bincount(F[:,j],n[:,a],len(V)) for j in range(F.shape[1])) for a in range(3)],1); return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
def weather(V,F,vox,seed,amp=1.,chip=1.,sag=.02,soft=3):
    """round the edges, bow the planes, chip the corners; returns attr edge (convexity)"""
    E=edges(F); V0=V; V=lap(V,E,soft); wide=lap(V,E,10); N=normals(V,F); cv=((V-wide)*N).sum(1); edge=np.clip(cv/(vox*.9),-1,1)
    p=V+seed*7.7
    d=.011*fbm(p,.9,2,seed)+.007*fbm(p,3.1,3,seed+5)+.0035*fbm(p,11,2,seed+9)
    c=sstep(.12,.6,fbm(p,2.6,3,seed+21))*np.clip(edge,0,1)*vox*1.7*chip
    V=V+N*(d*amp-c)[:,None]
    s=np.stack([fbm(p*[1,1,.6],.33,2,seed+k) for k in(31,32,33)],1)*sag*[1,1,.6]
    return V+s,F,{'edge':edge.astype(np.float32)}
def wall(key,add,sub,vox,seed,**k): return cached(('wall',key,add,sub,vox,seed,sorted(k.items())),lambda:weather(*remesh(*csg(add,sub),vox),vox,seed,**k))
# ---------------------------------------------------------------- stones, beams
def rbox(sz,r,n=7,seed=0,rough=.012,f=6.,twist=0.):
    """rounded irregular block, size sz, tc = local coords with long axis on X"""
    sz=np.array(sz,float); ns=[max(3,int(n*max(.35,min(3.,s/np.median(sz))))) for s in sz]; Vs,Fs=[],[];off=0
    for ax in range(3):
        a1,a2=[(1,2),(2,0),(0,1)][ax]
        for sg in(-1,1):
            w=lambda m:np.sign(np.linspace(-1,1,m))*np.abs(np.linspace(-1,1,m))**.8
            u,v=np.meshgrid(w(ns[a1]),w(ns[a2]),indexing='ij'); P=np.zeros(u.shape+(3,)); P[...,ax]=sg; P[...,a1]=u;P[...,a2]=v
            f_=grid_faces(ns[a1],ns[a2],off=off); Fs.append(f_ if sg>0 else f_[:,::-1]); Vs.append(P.reshape(-1,3)); off+=u.size
    V=np.concatenate(Vs)*sz/2; F=np.concatenate(Fs); r=min(r,sz.min()*.45); inn=np.clip(V,-(sz/2-r),sz/2-r); d=V-inn; L=np.linalg.norm(d,axis=1,keepdims=True)
    N=np.where(L>1e-6,d/np.maximum(L,1e-6),0); V=inn+N*np.minimum(L,r) 
    q=V+seed*3.37; V=V+N*(rough*fbm(q,f,3,seed))[:,None]+rough*.9*np.stack([fbm(q,f*.35,2,seed+k) for k in(3,4,5)],1)
    o=np.argsort(-sz); return V,F,{'tc':(V+[seed*1.7%31,seed*.9%17,seed*2.3%23]).astype(np.float32),'rnd':np.full(len(V),(seed*.6180339)%1,np.float32),'edge':np.clip((L[:,0]-r*.75)/(r*.4+1e-6),0,1)}
def beam(p0,p1,w,h,seed,rough=.008,n=9,round_=.35):
    p0,p1=np.array(p0,float),np.array(p1,float); L=np.linalg.norm(p1-p0); m=max(8,int(L/.045)); t=np.linspace(0,1,m); a=np.linspace(0,2*np.pi,4*n,endpoint=False)
    ex=2/(1-round_*.0+3.0); c,s=np.cos(a),np.sin(a); prof=np.stack([np.sign(c)*np.abs(c)**ex*w/2,np.sign(s)*np.abs(s)**ex*h/2],1)
    P=np.zeros((m,4*n,3)); P[...,0]=(t*L)[:,None]; P[...,1:]=prof[None]
    P=np.concatenate([P[:1]*[1,.02,.02],P[:1]*[1,.9,.9],P,P[-1:]*[1,.9,.9],P[-1:]*[1,.02,.02]]); P[1,:,0]-=.0; m+=4
    V=P.reshape(-1,3); q=V*[.25,1,1]+seed*5.1; nn=V*[0,1,1]; nn=nn/np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-6)
    V2=V+nn*(rough*1.6*fbm(q,9,3,seed)-rough*1.4*np.clip(fbm(q*[.5,1,1],26,2,seed+7)-.25,0,1)*2)[:,None]
    V2[:,1]+=rough*3*fbm(np.c_[V[:,0],V[:,0]*0,V[:,0]*0]+seed,.8,2,seed+1); V2[:,2]+=rough*2.4*fbm(np.c_[V[:,0],V[:,0]*0,V[:,0]*0]+seed,.7,2,seed+2)
    X=(p1-p0)/L; Z=np.array([0,0,1.]) if abs(X[2])<.9 else np.array([0,1.,0]); Y=np.cross(Z,X);Y/=np.linalg.norm(Y);Z=np.cross(X,Y)
    return V2@np.stack([X,Y,Z])+p0,grid_faces(m,4*n,wv=True)[:,::-1],{'tc':np.c_[V[:,0]+seed*1.3%29,np.tile(a,m)/(2*np.pi)*2*(w+h)*.9+seed*.7%13,V[:,2]*0+seed%7].astype(np.float32),'rnd':np.full(len(V),(seed*.6180339)%1,np.float32)}
def rock(seed,sub=3,flat=.75,rough=.05):
    r=np.random.default_rng(seed); import bmesh
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1); V=np.array([v.co for v in bm.verts]); F=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    n=r.normal(size=(13,3)); n/=np.linalg.norm(n,axis=1,keepdims=True); d=r.uniform(.55,.95,13); t=np.min(np.where(V@n.T>1e-3,d/np.maximum(V@n.T,1e-3),9),1); V=V*np.minimum(t,1.1)[:,None]
    V=V*[1,r.uniform(.7,.95),r.uniform(flat*.7,flat)]; V=V*(1+rough*fbm(V+seed,2.2,4,seed))[:,None]
    return V*.5,F,{'tc':(V*.5+seed).astype(np.float32),'edge':np.zeros(len(V),np.float32)}
# ---------------------------------------------------------------- turned pottery, baskets
def lathe(prof,n=72,wob=.012,seed=0,steps=90):
    prof=np.array(prof,float); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(prof,axis=0),axis=1))]); t=np.linspace(0,s[-1],steps)
    from scipy.interpolate import PchipInterpolator as PI
    R=np.maximum(PI(s,prof[:,0])(t),.0005);Z=PI(s,prof[:,1])(t); a=np.linspace(0,2*np.pi,n,endpoint=False)
    V=np.stack([R[:,None]*np.cos(a),R[:,None]*np.sin(a),np.repeat(Z[:,None],n,1)],-1).reshape(-1,3); sc=prof[:,0].max()
    k=1+wob*fbm(V/sc+seed,1.3,2,seed)*2+.0035*fbm(np.c_[V[:,2]*0,V[:,2]*0,V[:,2]/sc]+seed,22,2,seed+3); V[:,:2]*=k[:,None]; V[:,2]+=wob*sc*.8*fbm(V/sc+seed,.9,2,seed+8)
    return V,grid_faces(steps,n,wv=True)[:,::-1],{'tc':(V+seed).astype(np.float32),'rnd':np.full(len(V),(seed*.6180339)%1,np.float32),'v':np.repeat(t/s[-1],n).astype(np.float32)}
def tube(P,r,n=12,flat=1.,seed=0):
    P=np.array(P,float); from scipy.interpolate import CubicSpline as CS
    s=np.linspace(0,1,len(P)); t=np.linspace(0,1,max(24,len(P)*9)); C=CS(s,P)(t); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)
    ref=np.array([0.013,1.,.02]) if abs(T[:,1]).mean()<.6 else np.array([.02,.01,1.]); B=np.cross(T,ref);B/=np.linalg.norm(B,axis=1,keepdims=True);M=np.cross(B,T); a=np.linspace(0,2*np.pi,n,endpoint=False)
    r=np.interp(t,np.linspace(0,1,len(np.atleast_1d(r))),np.atleast_1d(r)) if np.ndim(r) else np.full(len(t),r)
    V=(C[:,None]+r[:,None,None]*(B[:,None]*np.cos(a)[:,None]*flat+M[:,None]*np.sin(a)[:,None])).reshape(-1,3); V=V+.06*r.mean()*np.stack([fbm(V/r.mean()*.25+seed,1,2,seed+k) for k in range(3)],1)
    return V,grid_faces(len(t),n,wv=True),{'tc':(V+seed).astype(np.float32),'rnd':np.full(len(V),(seed*.6180339)%1,np.float32),'v':np.full(len(V),.6,np.float32)}
def pithos(h=1.2,seed=1,handles=4):
    r=.33*h; V=[lathe([(.0,.01),(.4*r,0),(.47*r,.02*h),(.72*r,.25*h),(.96*r,.52*h),(1.*r,.66*h),(.9*r,.8*h),(.66*r,.9*h),(.6*r,.935*h),(.74*r,.955*h),(.76*r,.985*h),(.7*r,1.*h),(.55*r,.985*h),(.52*r,.93*h),(.7*r,.8*h),(.8*r,.6*h),(.4*r,.12*h),(0,.1*h)],96,.012,seed,150)]
    for z in(.3,.5,.72):                       # applied rope bands
        a=np.linspace(0,2*np.pi,240,endpoint=False); R=np.interp(z,[.25,.52,.66,.8],[.72,.96,1.,.9])*r; b=np.linspace(0,2*np.pi,8,endpoint=False)
        tw=.011*h*(1+.35*np.sin(a*46+b[:,None]*1.)).T; P=np.stack([(R+tw*np.cos(b))*np.cos(a)[:,None],(R+tw*np.cos(b))*np.sin(a)[:,None],z*h+tw*np.sin(b)*1.1+.004*np.sin(a*3)[:,None]],-1).reshape(-1,3)
        V.append((P,grid_faces(240,8,True,True),{'tc':(P+seed).astype(np.float32),'rnd':np.full(len(P),(seed*.6180339)%1,np.float32),'v':np.full(len(P),z,np.float32)}))
    for i in range(handles):
        a=i*2*np.pi/handles+.3; t=tube([(.93*r,0,.7*h),(1.13*r,0,.735*h),(1.14*r,0,.8*h),(.8*r,0,.845*h)],.021*h,12,1.7,seed+i); V.append((rotz(t[0],a),t[1],t[2]))
    return join(V)
def jug(seed=3,h=.3):
    """Cycladic jug with a raised beaked spout"""
    r=.36*h; V,F,A=lathe([(0,.012*h),(.5*r,0),(.56*r,.02*h),(.86*r,.17*h),(1.*r,.34*h),(.93*r,.5*h),(.62*r,.63*h),(.36*r,.7*h),(.33*r,.76*h),(.42*r,.86*h),(.5*r,.9*h),(.44*r,.9*h),(.36*r,.85*h),(.27*r,.76*h),(.3*r,.69*h),(.1*r,.6*h)],96,.012,seed,170)
    z=V[:,2]/h; t=np.clip((z-.7)/.2,0,1); ca=V[:,0]/np.maximum(np.hypot(V[:,0],V[:,1]),1e-6)
    f=np.clip(ca,0,1)**1.6*t**1.5; V[:,0]+=f*.2*h-t**1.5*.05*h; V[:,2]+=f*.17*h-np.clip(-ca,0,1)*t*.035*h; V[:,1]*=1-.62*f
    hd=tube([(-.2*r,0,.87*h),(-.72*r,0,.9*h),(-1.1*r,0,.74*h),(-1.0*r,0,.57*h),(-.8*r,0,.5*h)],[.03*h,.026*h,.026*h,.028*h,.036*h],14,1.5,seed); hd[2]['v']=np.interp(hd[0][:,2]/h,[.4,.9],[.45,.7]).astype(np.float32)
    A['v']=(V[:,2]/h).astype(np.float32); return join([(V,F,A),hd])
def basket(r=.25,h=.28,seed=1):
    V,F,A=lathe([(0,.0),(.8*r,0),(.9*r,.05*h),(1.05*r,.5*h),(1.1*r,.97*h),(1.13*r,1.*h),(1.06*r,1.*h),(1.*r,.5*h),(.84*r,.07*h),(0,.05*h)],240,.03,seed,170)
    a=np.arctan2(V[:,1],V[:,0]); k=34; row=V[:,2]/(.021); w=np.cos(a*k+np.pi*np.floor(row))*np.sin(np.pi*(row%1)); n=V*[1,1,0]; n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-6); V=V+n*(.0055*w)[:,None]
    A['edge']=w.astype(np.float32); hs=[]
    for s in(0,np.pi): t=tube([(1.08*r,-.09,.95*h),(1.16*r,-.05,1.14*h),(1.16*r,.05,1.14*h),(1.08*r,.09,.95*h)],.011,8,1,seed); hs.append((rotz(t[0],s),t[1],t[2]))
    return join([(V,F,A)]+hs)
def mortar(r=.24,h=.26,seed=1):
    V,F,A=lathe([(0,0),(.72*r,0),(.85*r,.1*h),(1.*r,.7*h),(1.*r,.94*h),(.93*r,1.*h),(.78*r,.98*h),(.7*r,.75*h),(.45*r,.42*h),(0,.35*h)],64,.05,seed,80); V=V+.01*np.stack([fbm(V+seed,7,3,seed+k) for k in range(3)],1); A['edge']=np.zeros(len(V),np.float32); return V,F,A
def loomweight(seed=1,R=.045):
    nu,nv=48,20; a=np.linspace(0,2*np.pi,nu,endpoint=False); b=np.linspace(0,2*np.pi,nv,endpoint=False); rh=.17*R; oc=np.array([0,.55*R])
    out=np.stack([np.cos(a),np.sin(a)],1)*R; inn=oc+np.stack([np.cos(a),np.sin(a)],1)*rh; m=(1+np.cos(b))/2; z=np.sign(np.sin(b))*np.abs(np.sin(b))**.6*.27*R
    P=inn[:,None]+(out-inn)[:,None]*m[None,:,None]; V=np.concatenate([P,np.repeat(z[None,:,None],nu,0)],-1).reshape(-1,3); V=V*(1+.05*fbm(V*20+seed,1,3,seed))[:,None]
    return V,grid_faces(nu,nv,True,True),{'tc':(V+seed).astype(np.float32),'rnd':np.full(len(V),(seed*.6180339)%1,np.float32),'v':np.full(len(V),.4,np.float32)}
def bed(seed=1,L=1.75,W=.72,H=.34):
    P=[];k=seed*31
    for x in(.05,L-.05):
        for y in(.05,W-.05): P.append(beam((x,y,0),(x,y,H+.09),.075,.075,k:=k+1,.005))
    for y in(.05,W-.05): P.append(beam((-.04,y,H),(L+.04,y,H+.01),.06,.07,k:=k+1,.006))
    for x in(.05,L-.05): P.append(beam((x,-.03,H),(x,W+.03,H),.06,.07,k:=k+1,.006))
    return join(P)
def bedcords(seed=1,L=1.75,W=.72,H=.34):
    P=[];r=np.random.default_rng(seed)
    for i in range(15): x=.1+i*(L-.2)/14; P.append(tube([(x,.05,H+.04),(x+.01,W*.5,H-.01-.03*r.random()),(x+r.normal(0,.01),W-.05,H+.04)],.006,6,1,i))
    for i in range(7): y=.1+i*(W-.2)/6; P.append(tube([(.05,y,H+.04),(L*.5,y,H-.03),(L-.05,y,H+.04)],.006,6,1,i+40))
    return join(P)
# ---------------------------------------------------------------- paving
def blue(rng,box,rf,n,mn=.0):
    pts=[];rad=[];cell={}
    for _ in range(n):
        p=rng.uniform([box[0],box[2]],[box[1],box[3]]); r=rf(rng); c=(int(p[0]//.8),int(p[1]//.8)); ok=True
        for i in(-1,0,1):
            for j in(-1,0,1):
                for q in cell.get((c[0]+i,c[1]+j),()):
                    if (pts[q][0]-p[0])**2+(pts[q][1]-p[1])**2<(.86*(rad[q]+r))**2: ok=False;break
                if not ok:break
            if not ok:break
        if ok: cell.setdefault(c,[]).append(len(pts)); pts.append(p); rad.append(r)
    return np.array(pts),np.array(rad)
def paving(box,res,inside,ground,seed=5):
    rng=np.random.default_rng(seed); r1=blue(rng,box,lambda r:r.choice([.36,.27,.19,.12],p=[.12,.28,.32,.28]),26000)
    P,R=r1; xs=np.arange(box[0],box[1],res); ys=np.arange(box[2],box[3],res); X,Y=np.meshgrid(xs,ys,indexing='ij'); q=np.stack([X.ravel(),Y.ravel()],1); keep=inside(q); 
    p3=np.c_[q,q[:,0]*0]; w=q+np.stack([fbm(p3,1.8,2,1)*.12+fbm(p3,9,3,2)*.03,fbm(p3,1.8,2,3)*.12+fbm(p3,9,3,4)*.03],1)
    t=cKDTree(P); d,i=t.query(w,k=7,workers=2); g=d-R[i]*.8; o=np.argsort(g,1); g=np.take_along_axis(g,o,1); i=np.take_along_axis(i,o,1); e=(g[:,1]-g[:,0])/2; s=i[:,0]
    rr=np.random.default_rng(seed+1); n=len(P); tl=rr.normal(0,.022,(n,2)); hh=rr.normal(0,.011,n); id_=rr.random(n); gap=.006+.016*rr.random(n)
    dl=q-P[s]; up=np.sqrt(sstep(0,1,np.clip((e-gap[s])/(.028+.02*id_[s]),0,1)))
    top=hh[s]+(dl*tl[s]).sum(1)+.007*fbm(p3+id_[s][:,None]*40,3.5,3,8)+.003*fbm(p3,16,2,9); lost=(id_[s]>.965)
    jt=-.03+.014*fbm(p3,5,3,10)+.004*fbm(p3,34,2,11); up=np.where(lost,0,up); silt=sstep(.15,.55,fbm(p3,.55,3,12))*.028
    z=np.maximum(jt+silt,jt*(1-up)+top*up); ex=np.clip((z-(jt+silt))/.008,0,1); V=np.c_[q,ground(q)+z]
    F=grid_faces(len(xs),len(ys)); F=F[keep[F].all(1)]; u=np.unique(F); m=-np.ones(len(V),np.int64); m[u]=np.arange(len(u))
    return V[u],m[F],{'rnd':id_[s][u].astype(np.float32),'stone':(up*ex)[u].astype(np.float32),'edge':np.clip(1-(e[u]-.02)/.05,0,1).astype(np.float32)}
def hfield(box,res,hf,keep=None):
    xs=np.arange(box[0],box[1],res); ys=np.arange(box[2],box[3],res); X,Y=np.meshgrid(xs,ys,indexing='ij'); q=np.stack([X.ravel(),Y.ravel()],1); z=hf(q); F=grid_faces(len(xs),len(ys)); V=np.c_[q,z]
    if keep is not None:
        k=keep(q,z); F=F[k[F].any(1)]; u=np.unique(F); m=-np.ones(len(V),np.int64); m[u]=np.arange(len(u)); V=V[u];F=m[F]
    return V,F,{}
# ---------------------------------------------------------------- instancing
def scatter(name,P,S,R,protos,seed=0,parent=None):
    """instance prototype meshes on points: one object per (proto) driven by geometry nodes"""
    rng=np.random.default_rng(seed); pick=rng.integers(0,len(protos),len(P)); obs=[]
    for k,pr in enumerate(protos):
        m=pick==k
        if not m.any(): continue
        me=bpy.data.meshes.new(f'{name}{k}'); n=int(m.sum()); me.vertices.add(n); me.vertices.foreach_set('co',np.asarray(P[m],np.float32).ravel())
        a=me.attributes.new('scl','FLOAT_VECTOR','POINT'); sc=np.asarray(S[m],np.float32); sc=np.repeat(sc[:,None],3,1) if sc.ndim==1 else sc; a.data.foreach_set('vector',sc.ravel())
        a=me.attributes.new('rt','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.asarray(R[m],np.float32).ravel())
        ob=bpy.data.objects.new(f'{name}{k}',me); bpy.context.scene.collection.objects.link(ob)
        g=bpy.data.node_groups.new(f'{name}{k}','GeometryNodeTree'); g.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry'); g.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry')
        N=g.nodes; i=N.new('NodeGroupInput');o=N.new('NodeGroupOutput');I=N.new('GeometryNodeInstanceOnPoints');oi=N.new('GeometryNodeObjectInfo');oi.inputs['Object'].default_value=pr; oi.inputs['As Instance'].default_value=True
        def att(nm): x=N.new('GeometryNodeInputNamedAttribute'); x.data_type='FLOAT_VECTOR'; x.inputs['Name'].default_value=nm; return next(s for s in x.outputs if s.enabled and s.name=='Attribute')
        L=g.links; L.new(i.outputs[0],I.inputs['Points']); L.new(oi.outputs['Geometry'],I.inputs['Instance']); L.new(att('scl'),I.inputs['Scale'])
        e=N.new('FunctionNodeEulerToRotation'); L.new(att('rt'),e.inputs[0]); L.new(e.outputs[0],I.inputs['Rotation']); L.new(I.outputs[0],o.inputs[0])
        md=ob.modifiers.new('g','NODES'); md.node_group=g; obs.append(ob)
    return obs
