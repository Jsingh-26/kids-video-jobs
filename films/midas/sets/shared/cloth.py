"""THE KEY CLOTH OF THE FILM: fine plain-woven wool dyed ochre with goethite (an iron mineral).
In shade, or lit from the front, it is ordinary dull ochre-brown cloth. When low sun or a lamp rakes across it TOWARDS the camera,
a golden sheen runs over the folds (a wide satin lobe following the threads; never metal).

Self-contained: needs only bpy + numpy. Units are metres. UVs are metres too, so the weave always has the right size.

    import cloth                                             # put sets/shared on sys.path, or copy this file
    M = cloth.material()                                     # sheen=, colour=, pitch=, name= are optional
    o = cloth.sheet('ochre', .60, .42, M, at=(0,0,.72))      # one layer lying on a surface, with soft rolled folds
    o = cloth.folded('ochre', .34, .26, M, layers=6, turn=.5)# a neat hand-folded stack; turn = how far the top layer is turned back, 0..1
    cloth.fuzz(o, 30000)                                     # stray wool fibres; only worth it closer than about 0.6 m

HOW TO LIGHT IT (this is what makes or breaks it)
  dull state : key light from behind or beside the camera, or cloth in shade with soft fill only.
  gold state : one small warm source low (5 to 25 degrees) on the FAR side or far-left/far-right, pointing at the cloth towards the camera. Move that
               lamp a few centimetres sideways between two plates and the sheen travels.
  Keep other lights off the far side, or the dull state will shine as well. `sheen=` 0..2 scales the lobe (1 = as tuned).
"""
import bpy, numpy as np, math
_P=[None]
def _noise(p,scale,seed=0,octaves=1,rough=.5):
    """smooth value noise about -1..1 at points p (n,3)"""
    p=np.asarray(p,np.float64); out=0; a=1; tot=0
    for k in range(octaves):
        q=p*scale*2**k+seed*3.7+k*7.31; i=np.floor(q).astype(np.int64); f=q-i; f=f*f*f*(f*(f*6-15)+10); r=0
        for c in range(8):
            d=np.array([(c>>b)&1 for b in range(3)]); j=i+d; h=(j[:,0]*374761393+j[:,1]*668265263+j[:,2]*2147483647+(seed+k*13)*1274126177)&0xffffffff; h=((h^(h>>13))*1274126177)&0xffffffff; h=((h^(h>>16))&0xffffff)/0xffffff*2-1
            r=r+h*np.prod(np.where(d==1,f,1-f),1)
        out=out+a*r; tot+=a; a*=rough
    return out*1.4/tot
# ------------------------------------------------------------------ material
class _N:
    """tiny node writer"""
    def __init__(s,t): s.t=t
    def set(s,i,v):
        if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,i)
        elif isinstance(v,tuple) and len(v)==3 and getattr(i,'type','')=='RGBA': i.default_value=(*v,1)
        else: i.default_value=v
    def n(s,kind,ins=None,out=0,**p):
        x=s.t.nodes.new('ShaderNode'+kind)
        for a,b in p.items(): setattr(x,a,b)
        for a,b in(ins or {}).items(): s.set(x.inputs[a],b)
        return x.outputs[out]
    def m(s,op,a,b=0.,c=0.): return s.n('Math',{0:a,1:b,2:c},operation=op)
    def add(s,*a):
        r=a[0]
        for b in a[1:]: r=s.m('ADD',r,b)
        return r
    def mul(s,*a):
        r=a[0]
        for b in a[1:]: r=s.m('MULTIPLY',r,b)
        return r
    def ramp(s,v,a,b,c=0.,d=1.): return s.n('MapRange',{'Value':v,'From Min':a,'From Max':b,'To Min':c,'To Max':d},interpolation_type='SMOOTHSTEP')
    def mix(s,f,a,b):
        x=s.t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; s.set(x.inputs[0],f); s.set(x.inputs[6],a); s.set(x.inputs[7],b); return x.outputs[2]
    def noise(s,v,scale,detail=3,rough=.55): return s.n('TexNoise',{'Vector':v,'Scale':scale,'Detail':detail,'Roughness':rough})
    def xyz(s,a=0.,b=0.,c=0.): return s.n('CombineXYZ',{0:a,1:b,2:c})
def shader(t,sheen=1.,colour=(.350,.228,.112),pitch=.0006,relief=1.):
    """adds the cloth nodes to node tree t; returns (surface shader socket, height socket in metres). For mixing with something else, e.g. a gold wipe."""
    k=_N(t); uv=k.n('UVMap'); s=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(uv,s.inputs[0]); U,V=s.outputs[0],s.outputs[1]
    # threads wander a little, like any hand loom
    wu=k.mul(k.m('SUBTRACT',k.noise(uv,55,3),.5),pitch*3.2); wv=k.mul(k.m('SUBTRACT',k.noise(k.n('VectorMath',{0:uv,1:(3,7,0)},operation='ADD'),55,3),.5),pitch*3.2)
    x=k.m('DIVIDE',k.add(U,wu),pitch); y=k.m('DIVIDE',k.add(V,wv),pitch*1.06); ix,iy=k.m('FLOOR',x),k.m('FLOOR',y); fx,fy=k.m('SUBTRACT',k.m('FRACT',x),.5),k.m('SUBTRACT',k.m('FRACT',y),.5)
    rx=k.n('TexWhiteNoise',{'W':ix},noise_dimensions='1D'); ry=k.n('TexWhiteNoise',{'W':k.add(iy,.37)},noise_dimensions='1D')
    # thread thickness: per thread, and along it (slubs)
    tx=k.noise(k.xyz(k.mul(ix,3.17),k.mul(y,.050),1.),1.,3,.6); ty=k.noise(k.xyz(k.mul(x,.050),k.mul(iy,3.17),7.),1.,3,.6)
    wx=k.add(.36,k.mul(rx,.10),k.mul(k.ramp(tx,.42,.80),.20)); wy=k.add(.36,k.mul(ry,.10),k.mul(k.ramp(ty,.42,.80),.20))
    def bulge(f,w): return k.m('SQRT',k.m('MAXIMUM',k.m('SUBTRACT',1.,k.m('POWER',k.m('DIVIDE',k.m('ABSOLUTE',f),w),2.)),0.))
    px=k.m('SUBTRACT',1.,k.mul(k.m('FLOORED_MODULO',ix,2.),2.)); py=k.m('SUBTRACT',1.,k.mul(k.m('FLOORED_MODULO',iy,2.),2.))
    hx=k.add(k.mul(k.m('SINE',k.mul(y,math.pi)),px,.42),k.mul(bulge(fx,wx),k.add(.62,k.mul(wx,.7)))); hy=k.add(k.mul(k.m('SINE',k.mul(x,math.pi)),py,-.42),k.mul(bulge(fy,wy),k.add(.62,k.mul(wy,.7))))
    top=k.m('GREATER_THAN',hx,hy); H=k.m('MAXIMUM',hx,hy)
    # spun yarn: fibres run slantwise round each thread
    sx=k.noise(k.xyz(k.add(k.mul(fx,7.),k.mul(y,2.2)),k.mul(y,.35),k.mul(ix,5.3)),1.5,3,.7); sy=k.noise(k.xyz(k.add(k.mul(fy,7.),k.mul(x,2.2)),k.mul(x,.35),k.mul(iy,5.3)),1.5,3,.7); fib=k.mix(top,k.xyz(sy,sy,sy),k.xyz(sx,sx,sx)); fib=k.m('MULTIPLY',fib,1.)
    rnd=k.m('MULTIPLY',k.mix(top,k.xyz(ry,ry,ry),k.xyz(rx,rx,rx)),1.); slub=k.m('MULTIPLY',k.mix(top,k.xyz(ty,ty,ty),k.xyz(tx,tx,tx)),1.)
    h=k.mul(k.add(k.mul(H,.30),k.mul(fib,.13)),pitch*relief); fz=k.mul(k.noise(uv,5200,2,.7),pitch*.05*relief); hh=k.add(h,fz)
    # colour: uneven dye, thread by thread and in soft clouds, darker between the threads, pale worn tops
    c0=tuple(colour); dk=tuple(v*f for v,f in zip(c0,(.52,.47,.46))); lt=tuple(v*f for v,f in zip(c0,(1.35,1.42,1.60)))
    c=k.mix(k.ramp(k.add(k.mul(rnd,.55),k.mul(k.noise(uv,9,4,.6),.75)),.30,1.0),dk,c0); c=k.mix(k.mul(k.ramp(k.add(k.mul(slub,.7),k.mul(fib,.45)),.52,.90),.55),c,lt); c=k.mix(k.ramp(H,.25,.80,.80,0.),c,tuple(v*.30 for v in c0))
    c=k.mix(k.mul(k.ramp(k.noise(k.n('VectorMath',{0:uv,1:(11,2,0)},operation='ADD'),16,5,.65),.56,.72),.35),c,tuple(v*f for v,f in zip(c0,(.62,.50,.40))))
    N=k.n('Bump',{'Height':hh,'Distance':1.,'Strength':1.}); Ns=k.n('Bump',{'Height':hh,'Distance':1.,'Strength':.42})
    base=k.n('BsdfPrincipled',{'Base Color':c,'Roughness':.92,'Normal':N,'Specular IOR Level':.12,'Sheen Weight':.10*sheen,'Sheen Roughness':.5,'Sheen Tint':(1.,.72,.38,1)})
    # goethite sheen: fine mineral plates lying along the fibres. Warp and weft each shine along their own direction
    tg=t.nodes.new('ShaderNodeTangent'); tg.direction_type='UV_MAP'; g=k.n('BsdfAnisotropic',{'Color':k.mix(k.ramp(fib,.3,.75),(.96,.52,.135),(1.,.72,.29)),'Roughness':k.add(.30,k.mul(rnd,.10)),'Anisotropy':.55,'Rotation':k.mul(top,.25),'Normal':Ns,'Tangent':tg.outputs[0]},distribution='MULTI_GGX')
    lw=k.n('LayerWeight',{'Blend':.35,'Normal':Ns},out=1); w=k.mul(k.add(.13,k.mul(lw,.52)),k.ramp(H,.30,.85,.15,1.),k.add(.70,k.mul(k.noise(uv,24,3,.6),.6)),sheen)
    return k.n('MixShader',{0:k.m('MINIMUM',w,.95),1:base,2:g}),hh
def material(name='ochre_cloth',**kw):
    """the finished cloth material. kw: sheen, colour, pitch, relief"""
    m=bpy.data.materials.new(name); m.use_nodes=True; m.node_tree.nodes.clear(); o=m.node_tree.nodes.new('ShaderNodeOutputMaterial'); s,_=shader(m.node_tree,**kw); m.node_tree.links.new(s,o.inputs[0]); return m
# ------------------------------------------------------------------ geometry
def _mesh(name,P,uv,mat,thick,at,rotz):
    n,m=P.shape[:2]; me=bpy.data.meshes.new(name); v=P.reshape(-1,3).astype(np.float32); i=np.arange(n-1)[:,None]; j=np.arange(m-1)[None]; f=np.stack([i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1],-1).reshape(-1,4).astype(np.int32)
    me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype=np.int32)); u=me.uv_layers.new(name='UVMap'); u.uv.foreach_set('vector',uv.reshape(-1,2).astype(np.float32)[f.ravel()].ravel()); me.update(calc_edges=True); me.shade_smooth()
    if mat: me.materials.append(mat)
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.location=at; o.rotation_euler=(0,0,rotz)
    if thick: s=o.modifiers.new('thick','SOLIDIFY'); s.thickness=thick; s.offset=-1; s.use_rim=True
    return o
def sheet_points(w,d,seed=1,folds=7,height=.016,res=.0016,rows=None,feet=(),flat=None):
    """points (n,m,3) and uv (n,m,2) of a cloth lying on z=0. folds: number of soft rolled ridges, or a list of (x,y,angle,width,height,length).
    feet: (x,y,radius) places pressed flat by things standing there. flat: function(x,y)->0..1 that lowers the folds (0 = flat)."""
    U=np.arange(-w/2,w/2+res,res); V=np.arange(-d/2,d/2+res,res); X0,Y0=np.meshgrid(U,V,indexing='ij'); p=np.stack([X0,Y0,0*X0],-1).reshape(-1,3); sh=X0.shape; N=lambda sc,s,o=1:_noise(p,sc,s,o).reshape(sh); w1,w2,w3=N(5,seed,2),N(16,seed+1,2),N(42,seed+2,2)
    X,Y,Z=X0.copy(),Y0.copy(),.0010+.0016*(w2+1)*.5+.0005*(w3+1)*.5; rng=np.random.default_rng(seed)
    if not hasattr(folds,'__len__'):
        a0=rng.uniform(-.5,.5); folds=[(rng.uniform(-.5,.5)*w,rng.uniform(-.5,.5)*d,a0+rng.normal(0,.45)+(1.3 if rng.random()<.25 else 0),rng.uniform(.007,.016),height*rng.uniform(.45,1.),rng.uniform(.25,.6)*max(w,d)) for _ in range(int(folds))]
    press=np.ones(sh)
    for x,y,r in feet: q=np.clip((np.hypot(X0-x,Y0-y)-r)/.045,0,1); press*=q*q*(3-2*q)*.98+.02
    if flat is not None: press=press*flat(X0,Y0)
    for x,y,a,wd,ht,L in folds:                     # a ridge that leans over: steep on one side, long and soft on the other
        c,s=math.cos(a),math.sin(a); l=(X0-x)*c+(Y0-y)*s; e=-(X0-x)*s+(Y0-y)*c+.045*w1*.6+.006*w2+.9*l*l*math.sin(a*7+x*9); ww=wd*(1+.35*w1+1.2*(l/L)**2); q=e/ww; amp=ht*np.exp(-(l/L)**4*1.5)*(1+.22*w2)*press; b=np.where(q>0,1/(1+(1.15*q)**4),np.exp(-(q*.95)**2)); Z=np.maximum(Z+amp*b*.55,amp*b)+0*Z; lean=amp*b*.55*np.exp(-np.maximum(q,0)); X+=-s*lean; Y+=c*lean
    Z=Z*(.12+.88*press)+.0004; e=np.minimum(w/2-np.abs(X0),d/2-np.abs(Y0)); Z+=.0012*np.exp(-((e-.006)/.0035)**2)            # a rolled hem
    edge=np.exp(-np.maximum(e,0)/.05); X+=edge*.006*w1; Y+=edge*.006*N(6,seed+5,2); return np.stack([X,Y,Z],-1),np.stack([X0,Y0],-1)
def sheet(name,w,d,mat=None,at=(0,0,0),rotz=0.,thick=.0009,**kw):
    """one layer lying on a surface (see sheet_points for seed, folds, height, res, feet, flat)"""
    P,uv=sheet_points(w,d,**kw); return _mesh(name,P,uv,mat,thick,at,rotz)
def folded(name,w,d,mat=None,layers=6,turn=0.,gap=.0042,seed=2,res=.0016,at=(0,0,0),rotz=0.,thick=.0011):
    """a hand-folded cloth: one long piece going back and forth, w wide and d deep, `layers` thick. Rounded fold edges face -y (front) and +y.
    turn 0..1: the top layer is turned back over itself from the front, showing a thick soft roll."""
    rng=np.random.default_rng(seed); path=[]; z=.001; arc=lambda y,z0,z1,sgn: [(y+sgn*math.sin(t)*abs(z1-z0)/2*1.25,(z0+z1)/2-math.cos(t)*(z1-z0)/2) for t in np.linspace(0,math.pi,12)[1:-1]]
    for k in range(layers):
        g=gap*rng.uniform(.75,1.3); a,b=(-d/2,d/2) if k%2==0 else (d/2,-d/2); a+=rng.normal(0,.0035)*(k>0); b+=rng.normal(0,.0035)
        if path: a=path_end
        ys=np.linspace(a,b,60); path+= [(y,z) for y in ys]; path_end=b+0.
        if k<layers-1: path+=arc(b,z,z+g,1 if k%2==0 else -1)
        z+=g
    if turn>0:                                    # turn the last run back over itself in a fat roll
        y1=path[-1][0]; sg=-1 if y1<0 else 1; keep=[q for i,q in enumerate(path) if i<len(path)-60 or sg*q[0]<d/2-turn*d*.5]; R=.0085; yb=keep[-1][0]; keep+=[(yb+sg*math.sin(t)*R*1.15,keep[-1][1]+R-math.cos(t)*R) for t in np.linspace(0,math.pi*.98,18)[1:]]; zt=keep[-1][1]; yy=np.linspace(keep[-1][0],yb-sg*turn*d*.42,50)[1:]; keep+=[(y,zt-(zt-z-.001)*min(1,i/26)**.8) for i,y in enumerate(yy)]; path=keep
    Q=np.array(path); s=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; S=np.arange(0,s[-1],res); q=np.stack([np.interp(S,s,Q[:,0]),np.interp(S,s,Q[:,1])],1); ker=np.ones(5)/5; q[2:-2]=np.stack([np.convolve(q[:,i],ker,'valid') for i in(0,1)],1)
    U=np.arange(-w/2,w/2+res,res); A,B=np.meshgrid(U,S,indexing='ij'); X=A.copy(); Y=np.broadcast_to(q[:,0],A.shape).copy(); Z=np.broadcast_to(q[:,1],A.shape).copy(); p=np.stack([X,Y,Z*.3],-1).reshape(-1,3); sh=A.shape; ztop=z
    sag=_noise(np.stack([X,Y,0*X],-1).reshape(-1,3),7,seed,2).reshape(sh); lf=Z/max(ztop,1e-6); Z=Z*(1+.10*sag)+.0018*lf*_noise(p,15,seed+1,2).reshape(sh)+.0006*lf*_noise(p,45,seed+2,2).reshape(sh); k=np.clip((np.abs(Y)-d*.32)/(d*.18),0,1); Y=Y+k*.006*_noise(np.stack([X,0*X,Z*40],-1).reshape(-1,3),9,seed+3,2).reshape(sh)
    ends=np.clip((np.abs(X)-w*.42)/(w*.08),0,1)**2; Z=Z*(1-.16*ends)+.0; X=X+.004*_noise(np.stack([0*X,B*1.,0*X],-1).reshape(-1,3),14,seed+4,2).reshape(sh)*ends*np.sign(X)
    return _mesh(name,np.stack([X,Y,np.maximum(Z,.0004)],-1),np.stack([A,B],-1),mat,thick,at,rotz)
def fuzz(o,count=20000,length=.0022,radius=.000011,seed=0,box=None,colour=(.55,.34,.14)):
    """stray wool fibres standing off the cloth, as one light mesh. box=(x0,x1,y0,y1) in the object's own space limits them to what the camera sees"""
    rng=np.random.default_rng(seed); me=o.data; v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); nn=np.empty_like(v).ravel(); me.vertices.foreach_get('normal',nn); nn=nn.reshape(-1,3); I=np.arange(len(v))
    if box: I=I[(v[:,0]>box[0])&(v[:,0]<box[1])&(v[:,1]>box[2])&(v[:,1]<box[3])]
    f=np.empty(len(me.polygons)*4,np.int32); me.loops.foreach_get('vertex_index',f); cell=float(np.median(np.linalg.norm(v[f[::4]]-v[f[1::4]],axis=1))); i=rng.choice(I,count); nr=nn[i]; jt=rng.normal(size=(count,3)); jt-=nr*(jt*nr).sum(1)[:,None]; p=v[i]+jt*cell*.6; d=rng.normal(size=(count,3)); d-=nr*(d*nr).sum(1)[:,None]; d/=np.linalg.norm(d,axis=1)[:,None]; L=(length*rng.lognormal(-.2,.55,count))[:,None]; d2=np.cross(nr,d); cv=rng.normal(0,.9,(count,1)); up=rng.uniform(.10,.75,(count,1)); m=6; P=[]
    for t in np.linspace(0,1,m): P.append(p+d*L*t+d2*L*cv*t*t*.6+nr*(L*up*np.sin(t*2.6)*.6))
    P=np.stack(P,1); side=np.cross(np.gradient(P,axis=1),nr[:,None]+.01); side/=np.linalg.norm(side,axis=2)[...,None]+1e-12; W=radius*np.linspace(1.2,.35,m)[None,:,None]; Vv=np.stack([P-side*W,P+side*W],2).reshape(-1,3); a=(np.arange(count)[:,None]*m*2+np.arange(m-1)[None]*2)[...,None]; F=(a+np.array([0,1,3,2])).reshape(-1,4).astype(np.int32)
    b=bpy.data.meshes.new(o.name+'_fuzz'); b.vertices.add(len(Vv)); b.vertices.foreach_set('co',Vv.astype(np.float32).ravel()); b.loops.add(F.size); b.loops.foreach_set('vertex_index',F.ravel()); b.polygons.add(len(F)); b.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32)); b.update(calc_edges=True)
    mt=bpy.data.materials.new(o.name+'_fuzz'); mt.use_nodes=True; t=mt.node_tree; t.nodes.clear(); k=_N(t); out=t.nodes.new('ShaderNodeOutputMaterial'); s=k.n('MixShader',{0:.45,1:k.n('BsdfDiffuse',{'Color':(*colour,1)}),2:k.n('BsdfTranslucent',{'Color':(*colour,1)})}); t.links.new(s,out.inputs[0]); b.materials.append(mt); q=bpy.data.objects.new(o.name+'_fuzz',b); bpy.context.scene.collection.objects.link(q); q.matrix_world=o.matrix_world.copy(); q.location=o.location; q.rotation_euler=o.rotation_euler; return q
# ------------------------------------------------------------------ test: python cloth.py OUT.png sheet|folded shade|lit [W H SPP]
if __name__=='__main__':
    import sys, os; from mathutils import Vector
    out,kind,state=sys.argv[1:4]; W,H,S=[int(x) for x in(sys.argv[4:7] or (640,360,24))]; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; M=material()
    o=sheet('c',.62,.46,M,folds=8) if kind=='sheet' else folded('c',.32,.24,M,layers=7,turn=.5,rotz=.2)
    fm=bpy.data.materials.new('floor'); fm.use_nodes=True; fm.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.10,.06,.035,1); fm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.7
    bpy.ops.mesh.primitive_plane_add(size=4); bpy.context.object.data.materials.append(fm); w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.85,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.25 if state=='shade' else .06
    def lamp(loc,e,size,col):
        l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=size; l.color=col; q=bpy.data.objects.new('l',l); sc.collection.objects.link(q); q.location=loc; q.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    lamp((-.9,-1.6,1.4),14 if state=='shade' else 2,1.2,(1,.95,.88)); 
    if state=='lit': lamp((-.9,.75,.24),7,.05,(1,.72,.42))
    cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.lens=85; cam.location=(0,-.95,.42); cam.rotation_euler=(Vector((0,0,.012))-cam.location).to_track_quat('-Z','Y').to_euler(); cd.dof.use_dof=True; cd.dof.focus_distance=.99; cd.dof.aperture_fstop=8
    sc.render.engine='CYCLES'; c=sc.cycles; c.samples=S; c.use_denoising=True; c.max_bounces=5; sc.render.threads_mode='FIXED'; sc.render.threads=2; sc.render.resolution_x,sc.render.resolution_y=W,H; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.filepath=os.path.abspath(out); bpy.ops.render.render(write_still=True)
