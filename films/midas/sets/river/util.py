"""Mesh, noise, instancing and shader-node helpers."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
def obj(name,verts,faces,mat=None,smooth=True,attrs=None,link=True,mats=None,mi=None):
    """fast mesh from numpy; faces (n,k) array or a list of such arrays"""
    fs=faces if isinstance(faces,list) else [faces]; fs=[np.asarray(f,np.int32) for f in fs if len(f)]; v=np.asarray(verts,np.float32); me=bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel())
    lv=np.concatenate([f.ravel() for f in fs]); ks=np.concatenate([np.full(len(f),f.shape[1],np.int32) for f in fs]); me.loops.add(len(lv)); me.loops.foreach_set('vertex_index',lv); me.polygons.add(len(ks)); me.polygons.foreach_set('loop_start',np.r_[0,np.cumsum(ks)[:-1]].astype(np.int32))
    for n,a in (attrs or {}).items():
        a=np.asarray(a,np.float32); at=me.attributes.new(n,'FLOAT' if a.ndim==1 else 'FLOAT_VECTOR','POINT'); at.data.foreach_set('value' if a.ndim==1 else 'vector',a.ravel())
    if mats:
        for m in mats: me.materials.append(m)
        me.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    elif mat: me.materials.append(mat)
    me.update(calc_edges=True)
    if smooth: me.shade_smooth()
    o=bpy.data.objects.new(name,me)
    if link: bpy.context.scene.collection.objects.link(o)
    return o
def gridfaces(n,m,wrap=False,flip=False):
    i=np.arange(n-1)[:,None]; j=np.arange(m if wrap else m-1)[None]; j1=(j+1)%m; f=np.stack([i*m+j,(i+1)*m+j,(i+1)*m+j1,i*m+j1],-1).reshape(-1,4); return f[:,::-1] if flip else f
class Bag:
    """collects pieces of one mesh"""
    def __init__(s): s.v=[];s.q=[];s.t=[];s.a={};s.n=0
    def add(s,v,f,/,**a):
        v=np.asarray(v,np.float32).reshape(-1,3); f=np.asarray(f); (s.q if f.shape[1]==4 else s.t).append(f+s.n); s.v.append(v)
        for k,x in a.items(): s.a.setdefault(k,[]).append(np.broadcast_to(np.asarray(x,np.float32).ravel() if np.ndim(x) else x,(len(v),)).astype(np.float32))
        s.n+=len(v)
    def obj(s,name,mat,link=False,smooth=True): return obj(name,np.concatenate(s.v),[np.concatenate(k) for k in(s.q,s.t) if k],mat,smooth,{k:np.concatenate(x) for k,x in s.a.items()},link)
def frames(P):
    P=np.asarray(P,float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; up=np.array([0,0,1.]) if abs(T[0][2])<.9 else np.array([1.,0,0]); N=np.zeros_like(P); x=np.cross(up,T[0]); N[0]=x/np.linalg.norm(x)
    for i in range(1,len(P)): x=N[i-1]-T[i]*np.dot(N[i-1],T[i]); N[i]=x/(np.linalg.norm(x)+1e-9)
    return T,N,np.cross(T,N)
def tube(P,R,seg=6):
    P=np.asarray(P,float); n=len(P); R=np.broadcast_to(np.asarray(R,float),(n,)); T,N,B=frames(P); a=np.linspace(0,2*np.pi,seg,endpoint=False); V=P[:,None]+R[:,None,None]*(np.cos(a)[None,:,None]*N[:,None]+np.sin(a)[None,:,None]*B[:,None]); return V.reshape(-1,3),gridfaces(n,seg,wrap=True)
# ---------- noise
_pr=np.random.default_rng(5); _P=np.tile(_pr.permutation(256),3).astype(np.int32); _G=_pr.normal(size=(256,3)); _G/=np.linalg.norm(_G,axis=1)[:,None]; _G=(_G*1.4).astype(np.float32)
def pn(x,y,z=0.,seed=0):
    """3D gradient noise, about -1..1"""
    x,y,z=np.broadcast_arrays(np.asarray(x,np.float32)+seed*17.31,np.asarray(y,np.float32)+seed*7.77,np.asarray(z,np.float32)+seed*3.33+.37); X=np.floor(x);Y=np.floor(y);Z=np.floor(z); fx,fy,fz=x-X,y-Y,z-Z; X=X.astype(np.int32)&255;Y=Y.astype(np.int32)&255;Z=Z.astype(np.int32)&255
    f=lambda t:t*t*t*(t*(t*6-15)+10); u,v,w=f(fx),f(fy),f(fz); r=0.
    for i in(0,1):
        for j in(0,1):
            for k in(0,1):
                g=_G[_P[_P[_P[(X+i)&255]+((Y+j)&255)]+((Z+k)&255)]]; r=r+(g[...,0]*(fx-i)+g[...,1]*(fy-j)+g[...,2]*(fz-k))*(u if i else 1-u)*(v if j else 1-v)*(w if k else 1-w)
    return r*1.15
def fbm(x,y,z=0.,oct=5,gain=.5,lac=2.03,seed=0,ridge=False):
    r=0.;a=1.;f=1.
    for o in range(oct): n=pn(np.asarray(x)*f,np.asarray(y)*f,np.asarray(z)*f,seed+o*3); r=r+a*((1-2*np.abs(n)) if ridge else n); a*=gain; f*=lac
    return r
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
# ---------- instancing
def _group(o):
    g=bpy.data.node_groups.new('inst_'+o.name,'GeometryNodeTree'); g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N=g.nodes; L=g.links
    i=N.new('NodeGroupInput'); q=N.new('NodeGroupOutput'); p=N.new('GeometryNodeInstanceOnPoints'); m=N.new('GeometryNodeMeshToPoints'); oi=N.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value=o; oi.inputs['As Instance'].default_value=True; oi.transform_space='ORIGINAL'
    def at(n): a=N.new('GeometryNodeInputNamedAttribute'); a.data_type='FLOAT_VECTOR'; a.inputs['Name'].default_value=n; return a.outputs['Attribute']
    L.new(i.outputs[0],m.inputs['Mesh']); L.new(m.outputs['Points'],p.inputs['Points']); L.new(oi.outputs['Geometry'],p.inputs['Instance']); L.new(at('rot'),p.inputs['Rotation']); L.new(at('scl'),p.inputs['Scale']); L.new(p.outputs['Instances'],q.inputs[0]); return g
ANIM=[]   # functions of t (seconds) that move what the wind and water move, so a clip needs only one build
def scatter(name,srcs,P,rot,scl,pick=None,rng=None):
    """instance srcs (list of unlinked objects) at points P with euler rot and scale"""
    P=np.asarray(P,np.float32); n=len(P); scl=np.asarray(scl,np.float32); scl=np.repeat(scl[:,None],3,1) if scl.ndim==1 else scl; pick=(rng or np.random.default_rng(1)).integers(0,len(srcs),n) if pick is None else pick; made=[]
    for k,s in enumerate(srcs):
        m=pick==k
        if not m.any(): continue
        me=bpy.data.meshes.new(f'{name}{k}'); me.vertices.add(int(m.sum())); me.vertices.foreach_set('co',P[m].ravel())
        for a,x in(('rot',rot),('scl',scl)): me.attributes.new(a,'FLOAT_VECTOR','POINT').data.foreach_set('vector',np.asarray(x,np.float32)[m].ravel())
        o=bpy.data.objects.new(f'{name}{k}',me); bpy.context.scene.collection.objects.link(o); o.modifiers.new('i','NODES').node_group=_group(s); made.append((o,m))
    return made
def tilt_rot(yaw,tilt,taz):
    """euler for: spin by yaw about own axis, then lean by tilt toward azimuth taz (angle from +x)"""
    out=np.zeros((len(yaw),3),np.float32)
    for i,(a,b,c) in enumerate(zip(yaw,tilt,taz)): out[i]=(Matrix.Rotation(b,3,Vector((-math.sin(c),math.cos(c),0)))@Matrix.Rotation(a,3,'Z')).to_euler('XYZ')
    return out
# ---------- shader nodes
HAZE=dict(on=False,D=1e9,col=(1,1,1),glow=(1,1,1),sun=(0,1,0),pw=8.,h=1e9,k=1.)
class NT:
    def __init__(s,mat): s.m=mat; s.w=not isinstance(mat,bpy.types.Material); mat.use_nodes=True; s.t=mat.node_tree; s.t.nodes.clear(); s.out=s.t.nodes.new('ShaderNodeOutputWorld' if s.w else 'ShaderNodeOutputMaterial'); s.haze=True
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
    def sub(s,a,b): return s.m2('SUBTRACT',a,b)
    def mul(s,a,b): return s.m2('MULTIPLY',a,b)
    def map(s,v,a,b,c=0,d=1,smooth=True): return s.n('MapRange',{'Value':v,'From Min':a,'From Max':b,'To Min':c,'To Max':d},interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR')
    def mix(s,f,a,b,blend='MIX'):
        x=s.t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=blend; s.set(x.inputs[0],f); s.set(x.inputs[6],a); s.set(x.inputs[7],b); return x.outputs[2]
    def vm(s,op,a,b=(0,0,0),out=0): return s.n('VectorMath',{0:a,1:b},operation=op,out=out)
    def scale(s,a,k): return s.n('VectorMath',{0:a,'Scale':k},operation='SCALE')
    def attr(s,name,out='Fac',kind='GEOMETRY'): x=s.t.nodes.new('ShaderNodeAttribute'); x.attribute_name=name; x.attribute_type=kind; return x.outputs[out]
    def pos(s): return s.n('NewGeometry',out='Position')
    def obj(s): return s.n('TexCoord',out='Object')
    def rnd(s): return s.n('ObjectInfo',out='Random')
    def sep(s,v): x=s.t.nodes.new('ShaderNodeSeparateXYZ'); s.set(x.inputs[0],v); return x.outputs
    def xyz(s,a=0,b=0,c=0): return s.n('CombineXYZ',{0:a,1:b,2:c})
    def noise(s,v,scale,detail=6,rough=.55,dist=0,out=0,w=None):
        d={'Vector':v,'Scale':scale,'Detail':detail,'Roughness':rough,'Distortion':dist}
        if w is not None: d['W']=w; return s.n('TexNoise',d,out=out,noise_dimensions='4D')
        return s.n('TexNoise',d,out=out)
    def vor(s,v,scale,feature='F1',out=0,rnd=1.,**k): return s.n('TexVoronoi',{'Vector':v,'Scale':scale,'Randomness':rnd,**k},feature=feature,out=out)
    def vmap(s,v,loc=(0,0,0),rot=(0,0,0),scale=(1,1,1)): return s.n('Mapping',{'Vector':v,'Location':loc,'Rotation':rot,'Scale':scale})
    def bump(s,h,dist,strength=1,normal=None):
        d={'Height':h,'Distance':dist,'Strength':strength}
        if normal: d['Normal']=normal
        return s.n('Bump',d)
    def up(s,normal=None): return s.sep(normal if normal else s.n('NewGeometry',out='Normal'))[2]
    def column(s,z,h):
        """mean of exp(-z/h) along the ray from the lens: haze that thins upwards with no visible edge"""
        zc=s.sep(s.n('CameraData',out=0) if False else s.n('VectorMath',{0:s.n('NewGeometry',out='Position'),1:s.scale(s.n('NewGeometry',out='Incoming'),s.n('LightPath',out='Ray Length'))},operation='ADD'))[2]; a=s.mul(s.m2('MAXIMUM',zc,0.),1/h); b=s.mul(s.m2('MAXIMUM',z,0.),1/h); lo=s.m2('MINIMUM',a,b); d=s.add(s.m2('ABSOLUTE',s.sub(a,b)),.01); return s.mul(s.m2('EXPONENT',s.mul(lo,-1.)),s.m2('DIVIDE',s.sub(1.,s.m2('EXPONENT',s.mul(d,-1.))),d))
    def end(s,sh,disp=None):
        H=HAZE
        if not s.w and s.haze and H['on']:
            lp=s.n('LightPath',out=None); g=s.n('NewGeometry',out=None); v=s.scale(g.outputs['Incoming'],-1.); d=s.m2('MAXIMUM',s.vm('DOT_PRODUCT',v,H['sun'],1),0.); L=lp.outputs['Ray Length']; z=s.sep(g.outputs['Position'])[2]
            dens=s.m2('EXPONENT',s.mul(s.m2('MAXIMUM',z,0.),-1/H['h'])); dens=s.add(s.mul(dens,.8),.2); f=s.sub(1.,s.m2('EXPONENT',s.mul(s.mul(L,-1/H['D']),dens if not H.get('int') else s.column(z,H['h'])))); f=s.mul(f,s.m2('MAXIMUM',lp.outputs['Is Camera Ray'],lp.outputs['Is Glossy Ray'])); c=s.mix(s.m2('POWER',d,H['pw']),H['col'],H['glow'])
            sh=s.n('MixShader',{0:f,1:sh,2:s.n('Emission',{0:c,1:H['k']})}); s.m.cycles.emission_sampling='NONE'
        s.t.links.new(sh,s.out.inputs['Surface']); return s.m
def mat(name): return NT(bpy.data.materials.new(name))
