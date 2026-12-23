"""Shared kit: numpy noise, fast meshes, terse shader nodes, finishing. All procedural."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix, Euler
rng=np.random.default_rng(7)
def reseed(s):
    global rng; rng=np.random.default_rng(s)
# ---------- noise
_P=np.random.default_rng(3).permutation(4096); _G=np.random.default_rng(4).normal(size=(4096,3)); _G/=np.linalg.norm(_G,axis=1)[:,None]
def _h(i,j,k): return _P[(_P[(_P[i&4095]+j)&4095]+k)&4095]
def perlin(p):
    p=np.asarray(p,float); i=np.floor(p).astype(np.int64); f=p-i; u=f*f*f*(f*(f*6-15)+10); r=0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1):
                g=_G[_h(i[...,0]+a,i[...,1]+b,i[...,2]+c)]; d=(g*(f-[a,b,c])).sum(-1)
                r=r+d*(u[...,0] if a else 1-u[...,0])*(u[...,1] if b else 1-u[...,1])*(u[...,2] if c else 1-u[...,2])
    return r*1.6
def fbm(p,oct=4,g=.5): 
    p=np.asarray(p,float); s=0; a=1
    for o in range(oct): s=s+a*perlin(p*2**o+o*17.3); a*=g
    return s
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
# ---------- mesh
def mesh(name,v,f,attrs=None,uv=None,mat=None,smooth=True):
    v=np.asarray(v,np.float32); me=bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel())
    fs=f if isinstance(f,list) else [f]; fs=[np.asarray(a,np.int32) for a in fs if len(a)]
    n=sum(a.size for a in fs); me.loops.add(n); li=np.concatenate([a.ravel() for a in fs]); me.loops.foreach_set('vertex_index',li); st=[];o=0
    for a in fs: st.append(o+np.arange(len(a))*a.shape[1]); o+=a.size
    st=np.concatenate(st).astype(np.int32); me.polygons.add(len(st)); me.polygons.foreach_set('loop_start',st)
    if uv is not None: u=me.uv_layers.new(name='UVMap'); u.uv.foreach_set('vector',np.asarray(uv,np.float32)[li].ravel())
    for k,a in (attrs or {}).items():
        a=np.asarray(a,np.float32); at=me.attributes.new(k,'FLOAT' if a.ndim==1 else 'FLOAT_VECTOR','POINT'); at.data.foreach_set('value' if a.ndim==1 else 'vector',a.ravel())
    me.update(calc_edges=True)
    if smooth: me.shade_smooth()
    if mat: me.materials.append(mat)
    return me
def put(me,loc=(0,0,0),rot=(0,0,0),sc=1,name=None,mw=None,col=None):
    o=bpy.data.objects.new(name or me.name,me); (col or bpy.context.scene.collection).objects.link(o)
    if mw is not None: o.matrix_world=mw
    else: o.location=loc; o.rotation_euler=rot; o.scale=(sc,)*3 if np.isscalar(sc) else sc
    return o
def grid(n,m,wrap=False,flip=False,o=0):
    i=np.arange(n-1)[:,None]; j=np.arange(m if wrap else m-1)[None]; j1=(j+1)%m; f=np.stack([i*m+j,(i+1)*m+j,(i+1)*m+j1,i*m+j1],-1).reshape(-1,4); return (f[:,::-1] if flip else f)+o
class Soup:
    """collects parts into one mesh"""
    def __init__(s): s.v=[];s.q=[];s.t=[];s.a={};s.u=[];s.n=0
    def add(s,v,q=None,t=None,uv=None,**at):
        v=np.asarray(v,float); s.v.append(v); 
        if q is not None: s.q.append(np.asarray(q)+s.n)
        if t is not None: s.t.append(np.asarray(t)+s.n)
        s.u.append(np.zeros((len(v),2)) if uv is None else uv)
        for k,a in at.items(): s.a.setdefault(k,[]).append(np.full(len(v),a,float) if np.isscalar(a) else np.asarray(a,float))
        s.n+=len(v); return s
    def make(s,name,mat=None,smooth=True):
        f=[np.concatenate(x) for x in (s.q,s.t) if x]; return mesh(name,np.concatenate(s.v),f,{k:np.concatenate(a) for k,a in s.a.items()},np.concatenate(s.u),mat,smooth)
def lathe(prof,seg=96,fn=None):
    """prof (n,2) r,z -> v,quads,uv"""
    p=np.asarray(prof,float); a=np.linspace(0,2*np.pi,seg,endpoint=False); r=np.maximum(p[:,0],1e-5); v=np.stack([r[:,None]*np.cos(a),r[:,None]*np.sin(a),np.broadcast_to(p[:,1:2],(len(p),seg))],-1).reshape(-1,3)
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; uv=np.stack(np.broadcast_arrays(a/(2*np.pi),L[:,None]),-1).reshape(-1,2)
    if fn: v=fn(v)
    return v,grid(len(p),seg,True,True),uv
def spline(pts,n):
    """Catmull-Rom, evenly spaced"""
    p=np.asarray(pts,float); q=np.r_[2*p[:1]-p[1:2],p,2*p[-1:]-p[-2:-1]]; o=[]
    for i in range(1,len(q)-2):
        t=np.linspace(0,1,24,endpoint=False)[:,None]; a,b,c,d=q[i-1:i+3]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    o=np.concatenate(o+[p[-1:]]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))]; s=np.linspace(0,L[-1],n); return np.stack([np.interp(s,L,o[:,k]) for k in range(o.shape[1])],-1)
def shell(prof,t):
    """turn an outer profile (centre bottom to rim) into a closed thin wall"""
    p=np.asarray(prof,float); T=np.gradient(p,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; N=np.stack([-T[:,1],T[:,0]],-1); inn=p+N*t; inn[:,0]=np.maximum(inn[:,0],0); inn[0,0]=0
    m=(p[-1]+inn[-1])/2+T[-1]*t*.5; return np.r_[p,m[None],inn[::-1]]
def sweep(P,sec,up=(0,0,1),cap=True):
    """section (n,m,2) or (m,2) along P; returns v,quads,tris,uv"""
    P=np.asarray(P,float); n=len(P); sec=np.asarray(sec,float); sec=np.broadcast_to(sec,(n,)+sec.shape[-2:]); m=sec.shape[1]; T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; up=np.array(up,float); N=np.zeros_like(P)
    x=up-T[0]*np.dot(up,T[0]); 
    if np.linalg.norm(x)<1e-3: x=np.cross(T[0],[.3,1,.1])
    N[0]=x/np.linalg.norm(x)
    for i in range(1,n): x=N[i-1]-T[i]*np.dot(N[i-1],T[i]); N[i]=x/np.linalg.norm(x)
    B=np.cross(T,N); v=(P[:,None]+sec[...,:1]*B[:,None]+sec[...,1:]*N[:,None]).reshape(-1,3); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    uv=np.stack(np.broadcast_arrays(L[:,None],np.arange(m)[None]/m),-1).reshape(-1,2); q=grid(n,m,True); t=None
    if cap:
        v=np.r_[v,P[:1],P[-1:]]; uv=np.r_[uv,uv[:1],uv[-1:]]; j=np.arange(m); j1=(j+1)%m; t=np.r_[np.stack([np.full(m,n*m),j,j1],-1),np.stack([np.full(m,n*m+1),(n-1)*m+j1,(n-1)*m+j],-1)]
    return v,q,t,uv
def circ(r,m=12,sx=1,sy=1,p=2): a=np.linspace(0,2*np.pi,m,endpoint=False); c,s=np.cos(a),np.sin(a); return np.stack([np.sign(c)*abs(c)**(2/p)*r*sx,np.sign(s)*abs(s)**(2/p)*r*sy],-1)
def tube(P,r,m=12,**k):
    r=np.broadcast_to(np.asarray(r,float),(len(P),)); return sweep(P,circ(1,m)[None]*r[:,None,None],**k)
def ring(R,r,seg=48,m=12,c=(0,0,0),nrm='z'):
    a=np.linspace(0,2*np.pi,seg,endpoint=False); b=np.linspace(0,2*np.pi,m,endpoint=False); x=(R+r*np.cos(b))*np.cos(a)[:,None]; y=(R+r*np.cos(b))*np.sin(a)[:,None]; z=np.broadcast_to(r*np.sin(b),x.shape); v=np.stack([x,y,z],-1).reshape(-1,3)
    v=v[:,{'z':[0,1,2],'y':[0,2,1],'x':[2,1,0]}[nrm]]+c; i=np.arange(seg)[:,None]; j=np.arange(m)[None]; i1=(i+1)%seg; j1=(j+1)%m; q=np.stack([i*m+j,i1*m+j,i1*m+j1,i*m+j1],-1).reshape(-1,4); return v,q
def ball(c,r,n=16,m=24):
    a=np.linspace(0,np.pi,n)[:,None]; b=np.linspace(0,2*np.pi,m,endpoint=False); v=np.stack(np.broadcast_arrays(np.sin(a)*np.cos(b),np.sin(a)*np.sin(b),np.cos(a)),-1).reshape(-1,3)*r+c; return v,grid(n,m,True)
def rotm(rx=0,ry=0,rz=0): return np.array(Euler((rx,ry,rz)).to_matrix())
# ---------- timbers: every vertex carries wc = place inside the log it was cut from, so rings, long grain and end grain agree
def timber(L,w,h,dx=.05,ds=.03,r=.008,wob=.004,adze=.0015,pith=None,seed=0,rag=(0,0),ends=6,crack=None):
    g=np.random.default_rng(seed); n=max(int(L/dx),6)+1
    def side(l): return np.linspace(-l/2+r,l/2-r,max(int(l/ds),3)+1)
    co=[]; 
    ar=np.linspace(0,np.pi/2,max(4,int(r*1.57/ds)+1))[1:-1]
    for (cx,cy,a0,pts) in ((w/2,h/2,0,None),): pass
    s=[]; y=side(h); x=side(w)
    s+= [(w/2,b) for b in y]; s+=[(w/2-r+r*math.cos(a),h/2-r+r*math.sin(a)) for a in ar]
    s+= [(a,h/2) for a in x[::-1]]; s+=[(-w/2+r-r*math.sin(a),h/2-r+r*math.cos(a)) for a in ar]
    s+= [(-w/2,b) for b in y[::-1]]; s+=[(-w/2+r-r*math.cos(a),-h/2+r-r*math.sin(a)) for a in ar]
    s+= [(a,-h/2) for a in x]; s+=[(w/2-r+r*math.sin(a),-h/2+r-r*math.cos(a)) for a in ar]
    s=np.array(s); m=len(s); X=np.linspace(-L/2,L/2,n); S=np.broadcast_to(s,(n,m,2)).copy(); XX=np.broadcast_to(X[:,None],(n,m)).copy()
    e=np.minimum(abs(abs(s[:,0])-w/2),1)+np.minimum(abs(abs(s[:,1])-h/2),1); edge=np.exp(-(e/.022)**2); off=g.uniform(-99,99,3)
    q=np.stack([XX,S[...,0],S[...,1]],-1)+off
    nr=S/np.linalg.norm(S,axis=-1,keepdims=True); d=wob*fbm(q*[1.3,3,3],3)+adze*fbm(q*[9,7,7],2); S+=nr*(d-edge[None]*np.minimum(r*.9+.055*np.maximum(perlin(q*[6,3,3])-.22,0)*min(1,r/.007),.3*min(w,h)))[...,None]          # worn, chipped arrises
    if crack is not None: S-=nr*crack(q-off,nr)[...,None]
    S[...,0]+=wob*1.2*perlin(np.stack([X*.7,X*0+off[0],X*0],-1))[:,None]; S[...,1]+=wob*.8*perlin(np.stack([X*.6,X*0+off[1],X*0],-1))[:,None]
    for sg,ra in ((0,rag[0]),(1,rag[1])):
        if ra>0:                       # splintered, broken end
            z=np.exp(-(X-X[0] if sg==0 else X[-1]-X)/(ra*1.6)); j=(np.maximum(fbm(np.stack([s[:,0]*7+off[0],s[:,1]*16,s[:,0]*0+sg],-1),2)+.3,0)+.35*np.abs(perlin(np.stack([s[:,0]*20,s[:,1]*70+off[1],s[:,0]*0+sg],-1))))*ra*1.5; XX+= (j[None]*z[:,None])*(1 if sg==0 else -1)
    V=[np.stack([XX,S[...,0],S[...,1]],-1).reshape(-1,3)]; Q=[grid(n,m,True,True)]; E=[np.broadcast_to(edge,(n,m)).ravel()]; CAP=[np.zeros(n*m)]; o=n*m
    for sg in (0,1):
        i=0 if sg==0 else n-1; base=np.stack([XX[i],S[i,:,0],S[i,:,1]],-1); ks=np.linspace(1,0,ends+1); c=base.mean(0); rr=[]
        for z in ks: u=c+(base-c)*max(z,.001); rag_=rag[sg]; u=u.copy(); bul=(fbm(np.stack([u[:,1]*18+off[1],u[:,2]*18,u[:,1]*0+7+sg],-1),3)*(rag_*.8+.002)+(0 if rag_ else 0))*(1-z**6); u[:,0]+=bul; rr.append(u)
        V.append(np.concatenate(rr)); Q.append(grid(ends+1,m,True,sg==1,o)); E.append(np.repeat(ks**8,m)); CAP.append(np.ones((ends+1)*m)); o+=(ends+1)*m
    V=np.concatenate(V); pi=pith if pith is not None else (g.uniform(-.35,.35)*w,g.choice([-1,1])*g.uniform(.15,.75)*h)
    tw=g.uniform(-.02,.02); wc=np.stack([V[:,0]+g.uniform(0,50),V[:,1]-pi[0]+tw*V[:,0]*.3,V[:,2]-pi[1]+g.uniform(-.02,.02)*V[:,0]*.4],-1)
    return dict(v=V,q=np.concatenate(Q),wc=wc,edge=np.concatenate(E),end=np.concatenate(CAP),rnd=g.random())
def addT(S,T,M=None,t=(0,0,0)):
    v=T['v'] if M is None else T['v']@np.asarray(M).T; S.add(v+np.asarray(t),T['q'],wc=T['wc'],edge=T['edge'],end=T['end'],rnd=T['rnd'])
AX=dict(x=np.eye(3),y=np.array([[0,-1,0],[1,0,0],[0,0,1.]]),z=np.array([[0,0,-1],[0,1,0],[1,0,0.]]))
# ---------- settle objects on a height map
class HF:
    def __init__(s,x0,x1,y0,y1,d,z=0.): s.x0,s.y0,s.d=x0,y0,d; s.h=np.full((int((x1-x0)/d)+1,int((y1-y0)/d)+1),float(z))
    def ij(s,p): i=np.clip(((p[:,0]-s.x0)/s.d).astype(int),0,s.h.shape[0]-1); j=np.clip(((p[:,1]-s.y0)/s.d).astype(int),0,s.h.shape[1]-1); return i,j
    def drop(s,p): i,j=s.ij(p); return (s.h[i,j]-p[:,2]).max()
    def stamp(s,p): i,j=s.ij(p); np.maximum.at(s.h,(i,j),p[:,2])
def settle(hf,pts,x,y,R=None,tries=60,tilt=.25,spread=.03,g=None,dense=None):
    """find a low resting pose near x,y: returns R(3,3), t"""
    g=g or rng; best=None; R0=np.eye(3) if R is None else R; cx=np.array([x,y]); sR,sx=tilt,spread; c=pts.mean(0)
    for k in range(tries):
        a=g.normal(size=3)*sR; R1=rotm(*a)@R0 if k else R0; xy=cx+(g.normal(size=2)*sx if k else 0); p=pts@R1.T+[xy[0],xy[1],0]; z=hf.drop(p); e=(R1@c)[2]+z
        if best is None or e<best[0]: best=(e,R1,np.array([xy[0],xy[1],z])); R0=R1; cx=xy; sR*=.93; sx*=.93
    _,R1,t=best; hf.stamp((dense if dense is not None else pts)@R1.T+t); return R1,t
def mw(R,t,s=1): M=Matrix(np.asarray(R)*s).to_4x4(); M.translation=Vector(t); return M
# ---------- shader nodes
class NT:
    def __init__(s,mat): s.m=mat; mat.use_nodes=True; s.t=mat.node_tree; s.t.nodes.clear(); s.out=s.t.nodes.new('ShaderNodeOutputMaterial' if isinstance(mat,bpy.types.Material) else 'ShaderNodeOutputWorld')
    def n(s,k,ins=None,out=0,**p):
        x=s.t.nodes.new('ShaderNode'+k)
        for a,b in p.items(): setattr(x,a,b)
        for a,b in (ins or {}).items(): s.set(x.inputs[a],b)
        return x.outputs[out] if out is not None else x
    def set(s,i,v):
        if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,i)
        else:
            try: i.default_value=v
            except Exception: i.default_value=(*v,1)
    def m2(s,op,a,b=0,c=0,clamp=False): return s.n('Math',{0:a,1:b,2:c},operation=op,use_clamp=clamp)
    def add(s,*a):
        r=a[0]
        for b in a[1:]: r=s.m2('ADD',r,b)
        return r
    def sub(s,a,b): return s.m2('SUBTRACT',a,b)
    def mul(s,*a):
        r=a[0]
        for b in a[1:]: r=s.m2('MULTIPLY',r,b)
        return r
    def pw(s,a,b): return s.m2('POWER',a,b)
    def inv(s,a): return s.m2('SUBTRACT',1,a)
    def mx(s,a,b): return s.m2('MAXIMUM',a,b)
    def map(s,v,a,b,c=0,d=1,smooth=True): return s.n('MapRange',{'Value':v,'From Min':a,'From Max':b,'To Min':c,'To Max':d},interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR')
    def mix(s,f,a,b,blend='MIX'):
        x=s.t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=blend; s.set(x.inputs[0],f); s.set(x.inputs[6],a); s.set(x.inputs[7],b); return x.outputs[2]
    def fmix(s,f,a,b): return s.n('Mix',{0:f,2:a,3:b})
    def attr(s,name,out='Fac'): x=s.t.nodes.new('ShaderNodeAttribute'); x.attribute_name=name; return x.outputs[out]
    def sep(s,v): x=s.t.nodes.new('ShaderNodeSeparateXYZ'); s.set(x.inputs[0],v); return x.outputs
    def xyz(s,a=0,b=0,c=0): return s.n('CombineXYZ',{0:a,1:b,2:c})
    def vm(s,op,a,b=(0,0,0),out=0,**k): return s.n('VectorMath',{0:a,1:b,**k},operation=op,out=out)
    def scl(s,v,x,y,z): return s.vm('MULTIPLY',v,(x,y,z))
    def noise(s,v,scale=1,detail=4,rough=.55,dist=0,out=0): return s.n('TexNoise',{'Vector':v,'Scale':scale,'Detail':detail,'Roughness':rough,'Distortion':dist},out=out)
    def vor(s,v,scale=1,out='Distance',rand=1,**p): x=s.n('TexVoronoi',{'Vector':v,'Scale':scale,'Randomness':rand},out=None,**p); return x.outputs[out]
    def bump(s,h,dist,strength=1,normal=None):
        d={'Height':h,'Distance':dist,'Strength':strength}
        if normal is not None: d['Normal']=normal
        return s.n('Bump',d)
    def pbr(s,col,rough,normal=None,metal=0,**k):
        d={'Base Color':col,'Roughness':rough,'Metallic':metal}
        if normal is not None: d['Normal']=normal
        d.update({a.replace('_',' '):b for a,b in k.items()}); return s.n('BsdfPrincipled',d)
    def end(s,sh,sock='Surface'): s.t.links.new(sh,s.out.inputs[sock]); return s.m
def mat(name): return NT(bpy.data.materials.new(name))
def upness(n): return n.sep(n.n('NewGeometry',out='Normal'))[2]
def pos(n): return n.n('NewGeometry',out='Position')
# ---------- finish
def load(p,keep=0):
    im=bpy.data.images.load(p); w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h,w,4)[...,:3]
def blur(a,s):
    from scipy.ndimage import gaussian_filter; from PIL import Image
    k=max(1,int(s/3)); b=np.stack([gaussian_filter(a[...,c],k*.5 if k>1 else s)[::k,::k] for c in range(3)],-1)
    if k>1:
        b=np.stack([gaussian_filter(b[...,c],s/k,mode='nearest') for c in range(3)],-1); b=np.stack([np.asarray(Image.fromarray(b[...,c].astype(np.float32)).resize((a.shape[1],a.shape[0]),Image.BICUBIC)) for c in range(3)],-1)
    return b
def finish(a,ev=0.,sat=1.05,grain=.018,bloom=1.,wb=(1.,1.,1.),vig=.22,seed=0):
    import os; grain=float(os.environ.get('GLOW_GRAIN',grain))   # GLOW_GRAIN=0 for plates that will be moved (grain is added per film frame)
    from scipy.ndimage import gaussian_filter
    h,w,_=a.shape; s=w/1920; hi=np.minimum(a,60.); g=sum(k*blur(hi,r*s) for k,r in((.030,5),(.022,16),(.016,55),(.014,170),(.010,420)))*bloom; a=a*(1-.08*bloom)+g; a=a*np.array(wb,np.float32)
    y,x=np.mgrid[0:h,0:w]; r2=((x-w/2)/(w/2))**2+((y-h/2)/(w/2))**2; a=a*(1-vig*r2)[...,None]; L=(a@np.array([.2126,.7152,.0722]))[...,None]; a=np.maximum(L+(a-L)*sat,0)*2**ev
    n=np.random.default_rng(1000+seed).normal(size=(h,w,3)).astype(np.float32); n=np.stack([gaussian_filter(n[...,c],.62*max(s,.5)) for c in range(3)],-1); n/=n.std(); n=n*.5+n.mean(-1,keepdims=True)*.6; L=(a@np.array([.2126,.7152,.0722]))[...,None]; return a*(1+grain*n*1.9*(.18/(L+.18))**.30)
def save(a,p,look='AgX - Medium High Contrast'):
    sc=bpy.context.scene; h,w,_=a.shape; im=bpy.data.images.new('o',w,h,float_buffer=True,alpha=False); im.colorspace_settings.name='Linear Rec.709'; im.pixels.foreach_set(np.concatenate([a,np.ones((h,w,1))],-1).astype(np.float32).ravel()); sc.view_settings.view_transform='AgX'; sc.view_settings.look=look; sc.view_settings.exposure=0; sc.render.image_settings.media_type='IMAGE'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGB'; sc.render.image_settings.color_depth='8'; im.save_render(p,scene=sc); bpy.data.images.remove(im)
