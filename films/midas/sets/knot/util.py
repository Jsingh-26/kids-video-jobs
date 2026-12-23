import bpy, math, numpy as np
from mathutils import Vector, Matrix
def obj(name,verts,faces,mat=None,parent=None,uv=None,smooth=True,attrs=None,col=None):
    """fast mesh from numpy arrays; faces (n,4) or (n,3) int array; uv per vertex (n,2)"""
    v=np.asarray(verts,np.float32); f=np.asarray(faces,np.int32); me=bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel())
    k=f.shape[1]; me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype=np.int32))
    if uv is not None: u=me.uv_layers.new(name='UVMap'); u.uv.foreach_set('vector',np.asarray(uv,np.float32)[f.ravel()].ravel())
    for n,a in (attrs or {}).items():
        a=np.asarray(a,np.float32); t='FLOAT' if a.ndim==1 else 'FLOAT_VECTOR'; at=me.attributes.new(n,t,'POINT'); at.data.foreach_set('value' if a.ndim==1 else 'vector',a.ravel())
    me.update(calc_edges=True); me.validate() if False else None
    if smooth: me.shade_smooth()
    if mat: me.materials.append(mat)
    o=bpy.data.objects.new(name,me); (col or bpy.context.scene.collection).objects.link(o); o.parent=parent; return o
def gridfaces(n,m,wrap=False,flip=False):
    i=np.arange(n-1)[:,None]; j=np.arange(m if wrap else m-1)[None]; j1=(j+1)%m; a=i*m+j; b=(i+1)*m+j; c=(i+1)*m+j1; d=i*m+j1
    f=np.stack([a,b,c,d],-1).reshape(-1,4); return f[:,::-1] if flip else f
def tube(P,R,seg=10,cap=True,twist=0,flat=None):
    """tube along points P with radii R -> verts, faces, uv(length m, angle)"""
    P=np.asarray(P,float); n=len(P); R=np.broadcast_to(np.asarray(R,float),(n,)); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9
    up=np.array([0,0,1.]) if abs(T[0][2])<.9 else np.array([1.,0,0]); N=np.zeros_like(P); x=np.cross(up,T[0]); x/=np.linalg.norm(x); N[0]=x
    for i in range(1,n): x=N[i-1]-T[i]*np.dot(N[i-1],T[i]); N[i]=x/np.linalg.norm(x)
    B=np.cross(T,N); a=np.linspace(0,2*np.pi,seg,endpoint=False); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    A=a[None]+0; V=P[:,None]+R[:,None,None]*(np.cos(A)[...,None]*N[:,None]*(flat or 1)+np.sin(A)[...,None]*B[:,None]); F=gridfaces(n,seg,wrap=True)
    uv=np.stack(np.broadcast_arrays(L[:,None],a[None]/(2*np.pi)),-1).reshape(-1,2); V=V.reshape(-1,3)
    if cap:
        c0,c1=len(V),len(V)+1; V=np.r_[V,P[:1],P[-1:]]; uv=np.r_[uv,[[0,.5]],[[L[-1],.5]]]; j=np.arange(seg); j1=(j+1)%seg; F=np.r_[F,np.stack([np.full(seg,c0),j,j1,j1],-1)[:, [0,1,2,2]][:0].reshape(-1,4)]
        t=np.r_[np.stack([np.full(seg,c0),j,j1],-1),np.stack([np.full(seg,c1),(n-1)*seg+j1,(n-1)*seg+j],-1)]
        F=np.r_[F,np.c_[t,t[:,2:]][:, :4]*0+np.c_[t,t[:,:1]]][:len(F)]  # caps left open: hidden at this distance
        V=V[:-2]; uv=uv[:-2]
    return V,F,uv
def merge(parts):
    V=[];F=[];U=[];S=[];o=0
    for i,(v,f,u) in enumerate(parts): V.append(v);F.append(f+o);U.append(u);S.append(np.full(len(v),i,float));o+=len(v)
    return np.concatenate(V),np.concatenate(F),np.concatenate(U),np.concatenate(S)
class NT:
    """terse node builder"""
    def __init__(s,mat): s.m=mat; mat.use_nodes=True; s.t=mat.node_tree; s.t.nodes.clear() ; s.out=s.t.nodes.new('ShaderNodeOutputMaterial' if isinstance(mat,bpy.types.Material) else 'ShaderNodeOutputWorld')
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
    def add(s,a,b): return s.m2('ADD',a,b)
    def mul(s,a,b): return s.m2('MULTIPLY',a,b)
    def map(s,v,a,b,c=0,d=1,smooth=True): return s.n('MapRange',{'Value':v,'From Min':a,'From Max':b,'To Min':c,'To Max':d},interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR')
    def mix(s,f,a,b,blend='MIX'):
        x=s.t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=blend; s.set(x.inputs[0],f); s.set(x.inputs[6],a); s.set(x.inputs[7],b); return x.outputs[2]
    def attr(s,name,out='Fac'): x=s.t.nodes.new('ShaderNodeAttribute'); x.attribute_name=name; return x.outputs[out]
    def uv(s): return s.n('UVMap')
    def sep(s,v): x=s.t.nodes.new('ShaderNodeSeparateXYZ'); s.set(x.inputs[0],v); return x.outputs
    def xyz(s,a=0,b=0,c=0): return s.n('CombineXYZ',{0:a,1:b,2:c})
    def noise(s,v,scale,detail=6,rough=.55,dist=0,out=0): return s.n('TexNoise',{'Vector':v,'Scale':scale,'Detail':detail,'Roughness':rough,'Distortion':dist},out=out)
    def white(s,v): return s.n('TexWhiteNoise',{'Vector':v})
    def bump(s,h,dist,strength=1,normal=None):
        d={'Height':h,'Distance':dist,'Strength':strength}
        if normal: d['Normal']=normal
        return s.n('Bump',d)
    def endc(s,sh,avg):
        """full material where the camera looks, a plain matt colour for bounced light: same picture, far fewer noise lookups"""
        return s.end(s.n('MixShader',{0:s.n('LightPath',out=0),1:s.n('BsdfDiffuse',{'Color':avg}),2:sh}))
    def end(s,sh,sock='Surface'): s.t.links.new(sh,s.out.inputs[sock]); return s.m
def mat(name): return NT(bpy.data.materials.new(name))

# ---- added for this set ----
_G=np.random.default_rng(7).normal(size=(4096,3)).astype(np.float32); _G/=np.linalg.norm(_G,axis=1)[:,None]
def pn(p,seed=0):
    """3d gradient noise about -1..1, p (n,3)"""
    p=np.asarray(p,np.float32)+seed*17.37; i=np.floor(p).astype(np.int64); f=p-i; u=f*f*f*(f*(f*6-15)+10); r=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):
                h=((i[:,0]+a)*73856093^(i[:,1]+b)*19349663^(i[:,2]+c)*83492791)&0x7fffffff; h=(h^(h>>13))*1274126177; g=_G[(h>>7)&4095]
                w=(u[:,0] if a else 1-u[:,0])*(u[:,1] if b else 1-u[:,1])*(u[:,2] if c else 1-u[:,2]); r=r+w*(g[:,0]*(f[:,0]-a)+g[:,1]*(f[:,1]-b)+g[:,2]*(f[:,2]-c))
    return r*1.6
def fbm(p,oct=4,rough=.5,seed=0):
    r=0;a=1;s=0
    for k in range(oct): r=r+a*pn(np.asarray(p)*2**k,seed+k*3); s+=a; a*=rough
    return r/s
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def hair(name,P,R,mat,strand_attr=None):
    """P (k,n,3) curves with n points, R (k,n) or scalar radius"""
    k,n,_=P.shape; h=bpy.data.hair_curves.new(name); h.add_curves([n]*k); h.attributes['position'].data.foreach_set('vector',P.astype(np.float32).ravel()) if 'position' in h.attributes else h.position_data.foreach_set('vector',P.astype(np.float32).ravel())
    a=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT'); a.data.foreach_set('value',np.broadcast_to(np.asarray(R,np.float32),(k,n)).ravel().astype(np.float32))
    if strand_attr is not None: b=h.attributes.new('rnd','FLOAT','CURVE'); b.data.foreach_set('value',np.asarray(strand_attr,np.float32))
    h.materials.append(mat); o=bpy.data.objects.new(name,h); bpy.context.scene.collection.objects.link(o); return o
