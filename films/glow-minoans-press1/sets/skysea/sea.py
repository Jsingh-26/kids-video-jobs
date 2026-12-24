"""Water: a camera-shaped fan of vertices moved by the FFT waves (ocean.py). Shore and beach hand in the ground height so that waves die out in the shallows and foam gathers at the edge."""
import numpy as np, math, bpy
from scipy.ndimage import map_coordinates, gaussian_filter
from util import *; from cfg import *; import ocean
RIPS={'rip2':(ocean.TILES[2],2),'rip3':(ocean.TILES[3],3),'rip4':(ocean.RIP,None)}
def seamat(shallow=(.010,.066,.075),pumice=False):
    t=mat('sea'); w=t.attr('wpos','Vector'); foam=t.attr('foam'); ro=t.attr('rough'); hz=t.attr('hz'); far=t.attr('dist'); dep=t.attr('depth')
    gust=t.map(t.noise(w,.035,3,.5),.35,.65,.55,1.3); X,Y,_=t.sep(w); near=t.map(far,500,1700,1,0); sl=None
    for name,(T,k) in RIPS.items():
        im=bpy.data.images.new(name,T.N,T.N,float_buffer=True,alpha=False); im.colorspace_settings.name='Non-Color'; L=T.L; tx=t.n('TexImage',{'Vector':t.xyz(t.m2('DIVIDE',X,L),t.m2('DIVIDE',Y,L),0)},image=im,interpolation='Cubic' if T.N<1000 else 'Linear')
        wt=t.mul(near,gust if k is None else t.mul(t.attr(name),t.add(t.mul(gust,.5),.5))); wt=t.mul(wt,t.map(dep,.0,.5,.35,1)); v=t.n('VectorMath',{0:tx,'Scale':wt},operation='SCALE'); sl=v if sl is None else t.n('VectorMath',{0:sl,1:v},operation='ADD')
    sx,sy,_=t.sep(sl); geo=t.n('NewGeometry',out=None); vm=lambda op,a,b,out=0:t.n('VectorMath',{0:a,1:b},operation=op,out=out); n0=t.n('VectorMath',{0:vm('SUBTRACT',geo.outputs['Normal'],t.xyz(sx,sy,0))},operation='NORMALIZE'); I=geo.outputs['Incoming']; c=vm('DOT_PRODUCT',n0,I,1)
    flip=t.m2('SUBTRACT',t.m2('SQRT',t.add(t.mul(c,c),.0006)),c); nb=t.n('VectorMath',{0:vm('ADD',n0,t.n('VectorMath',{0:I,'Scale':flip},operation='SCALE'))},operation='NORMALIZE')
    # open Aegean: very clear, so little light comes back and it is blue; thin crests go blue-green
    deep=t.mix(t.map(hz,-.25,.75),(.0026,.019,.050),(.009,.060,.092)); deep=t.mix(t.map(dep,.3,5.,1,0),deep,shallow); ro2=t.m2('MAXIMUM',t.mul(ro,.8),.03)
    wat=t.n('BsdfPrincipled',{'Base Color':deep,'Roughness':ro2,'IOR':1.333,'Normal':nb})
    clear=t.n('MixShader',{0:t.n('Fresnel',{'IOR':1.333,'Normal':nb}),1:t.n('BsdfTransparent',{'Color':(.93,.97,.96,1)}),2:t.n('BsdfGlossy',{'Color':(1,1,1,1),'Roughness':ro2,'Normal':nb})}); wat=t.n('MixShader',{0:t.map(dep,.0,.42,.0,1.),1:clear,2:wat})      # you see the bottom in the last metre
    f1=t.noise(w,5.2,10,.76,.5); vd=t.n('VectorMath',{0:w,1:t.n('VectorMath',{0:t.noise(w,3.,4,out=1),'Scale':.16},operation='SCALE')},operation='ADD'); vo=t.n('TexVoronoi',{'Vector':vd,'Scale':3.1},feature='DISTANCE_TO_EDGE'); vo2=t.n('TexVoronoi',{'Vector':vd,'Scale':11.},feature='DISTANCE_TO_EDGE')
    lace=t.m2('MAXIMUM',t.map(vo,.0,.12,1,0),t.mul(t.map(vo2,.0,.16,1,0),.75)); lo=t.m2('SUBTRACT',.83,t.mul(t.m2('MINIMUM',foam,1.05),.40)); solid=t.map(t.add(f1,t.mul(lace,.17)),lo,t.add(lo,.15)); fm=t.mul(t.mul(solid,t.map(foam,.03,.2)),.92)
    fo=t.n('BsdfPrincipled',{'Base Color':t.mix(t.map(f1,.32,.68),(.42,.43,.43),(.80,.81,.80)),'Roughness':.8,'Normal':t.bump(t.add(f1,t.mul(lace,.3)),.05,1.)}); a=t.n('MixShader',{0:fm,1:wat,2:fo})
    if pumice:
        ra=t.attr('raft'); g_=None
        for sc_,k_ in ((34.,.62),(78.,.80),(170.,.9)):
            vo_=t.n('TexVoronoi',{'Vector':t.xyz(X,Y,0),'Scale':sc_,'Randomness':1.},out=None); rnd_=t.sep(vo_.outputs['Color'])[0]; on=t.m2('GREATER_THAN',t.mul(ra,k_),rnd_); m_=t.mul(on,t.map(vo_.outputs['Distance'],.30,.40,1,0)); g_=m_ if g_ is None else t.m2('MAXIMUM',g_,m_)
        g_=t.mul(g_,t.map(far,18,60,1,0)); g_=t.m2('MAXIMUM',g_,t.mul(t.mul(ra,.62),t.map(far,14,60,0,1))); a=t.n('MixShader',{0:g_,1:a,2:t.n('BsdfPrincipled',{'Base Color':t.mix(t.map(t.noise(w,40.,3,.6),.35,.65),(.17,.155,.14),(.43,.40,.365)),'Roughness':.85})})
    return t.end(t.n('MixShader',{0:t.attr('veil'),1:a,2:t.n('BsdfTransparent',{'Color':(1,1,1,1)})}))
class Sea:
    def __init__(s,fov,nc=900,nr=2200,R0=6.,R1=9000.,haze=1.,ground=None,foamf=None,surf=None,h=2.,caps=1.,raft=None):
        s.nc,s.nr=nc,nr; s.ground,s.foamf,s.surf=ground,foamf,surf; s.caps=caps; s.raft=raft; az=np.radians(np.linspace(-fov/2-4,fov/2+4,nc))
        # rows spread evenly in the picture near by, and by ratio far away
        a=np.linspace(math.atan(R0/h),math.atan(260./h),int(nr*.45)); r1=np.tan(a)*h; r2=np.geomspace(R0,R1,nr-len(r1)); r=np.sort(np.r_[r1,r2]); r=np.maximum.accumulate(r+np.arange(nr)*1e-5)
        s.A,s.Rr=np.meshgrid(az,r,indexing='ij'); s.x=(s.Rr*np.sin(s.A)).astype(np.float32); s.y=(s.Rr*np.cos(s.A)).astype(np.float32)
        cell=np.maximum(gaussian_filter(np.gradient(r),4)[None]*.5,s.Rr*(az[1]-az[0])); s.fade=[np.clip((l/cell-2.)/3.5,0,1)**.8 for l in ocean.LMIN]; s.fade[3]=np.clip((.55/cell-1.6)/3,0,1); full=[f.copy() for f in s.fade]
        g=np.full_like(s.x,-99.) if ground is None else ground(s.x,s.y).astype(np.float32); s.depth=np.clip(-g,0,99)
        for i,l in enumerate((6.,5.,1.2,.25)): s.fade[i]=s.fade[i]*np.clip(s.depth/l,0,1)**.8*np.clip((5200-s.Rr)/3200,0,1)
        nr_=np.clip(1-(s.Rr-500)/1200,0,1); nr_=nr_*nr_*(3-2*nr_); un=sum(T.slope*np.maximum(1-f**2-(nr_**2 if n>=2 else 0)*(1-f**2),0) for n,(T,f) in enumerate(zip(ocean.TILES,full)))+ocean.RIP.slope*(1-nr_**2); s.rough=np.sqrt(np.sqrt(2*un+1e-6)).astype(np.float32)
        s.res={k:np.sqrt(1-full[n]**2).astype(np.float32) for k,(T,n) in RIPS.items() if n is not None}; s.veil=(1-np.exp(-(s.Rr/(2700/haze))**1.25)).astype(np.float32); s.curv=-(s.Rr**2)/(2*6.371e6*1.16); s.o=None; s.mat=seamat(pumice=raft is not None)
    def disp(s,t):
        d,J=ocean.at(t,s.x,s.y,fade=s.fade,chop=ocean.CHOP)
        if s.surf is not None: d=d+s.surf(s.x,s.y,t)
        return d,J
    def ripples(s,t):
        for k,(T,n) in RIPS.items(): a,b=ocean.slopes(T,t); px=np.ones((T.N*T.N,4),np.float32); px[:,0]=a.T.ravel(); px[:,1]=b.T.ravel(); px[:,2]=0; im=bpy.data.images[k]; im.pixels.foreach_set(px.ravel()); im.update()
    def set(s,f):
        t=t_of(f); s.ripples(t); d,J=s.disp(t); P=np.stack([s.x+d[...,0],s.y+d[...,1],d[...,2]+s.curv],-1); wp=np.stack([s.x,s.y,d[...,2]*1.6+t*.10],-1).astype(np.float32)
        fo=np.clip(.36-J,0,.4)*3.2 if not np.isscalar(J) else 0*s.x; fo=fo*(s.Rr<900)*s.caps
        if s.foamf is not None: fo=np.maximum(fo,s.foamf(s.x,s.y,t,d[...,2]))
        A=dict(wpos=wp,foam=fo,hz=d[...,2]); ch=lambda a:np.ascontiguousarray(a.reshape(-1,3) if a.ndim==3 else a.ravel(),np.float32)
        if s.o is None: A.update(**s.res,rough=s.rough,veil=s.veil,dist=s.Rr,depth=s.depth); A.update(raft=s.raft(s.x,s.y)) if s.raft is not None else None; s.o=obj('sea',ch(P),gridfaces(s.nc,s.nr,flip=True),s.mat,attrs={k:ch(v) for k,v in A.items()})
        else:
            me=s.o.data; me.vertices.foreach_set('co',ch(P).ravel())
            for k,v in A.items(): me.attributes[k].data.foreach_set('vector' if v.ndim==3 else 'value',ch(v).ravel())
            me.update()
