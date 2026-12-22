"""Water: a camera-shaped fan of vertices moved by the FFT waves, plus the ship's bow wave and wake, plus foam that is carried and fades."""
import numpy as np, math, bpy, os
from scipy.ndimage import map_coordinates, gaussian_filter
from util import *; from cfg import *; import ocean, sky
try: import hull
except ImportError: hull=None      # open sea, no ship
def ship_uv(x,y,yaw=0):
    c,s=math.cos(yaw),math.sin(yaw); f=FWD*c+PORT*s; p=PORT*c-FWD*s; dx,dy=x-SHIP0[0],y-SHIP0[1]; return dx*f[0]+dy*f[1],dx*p[0]+dy*p[1]
_s=np.linspace(-9,9,721); _hw=np.where(np.abs(_s)<hull.L,hull.waterline_half(np.clip(_s,-hull.L,hull.L)),0) if hull else 0*_s
_dhw=np.gradient(gaussian_filter(_hw,8),_s)
SB=6.95                                  # where the stem meets the water
def bow_wave(x,y,yaw,kick):
    """extra height made by the hull pushing through the water; kick is how hard the bow is digging in (about 0.4..1.8)"""
    s,n=ship_uv(x,y,yaw); a=np.abs(n); hw=np.interp(s,_s,_hw); e=a-hw; back=SB-s; z=np.zeros_like(x)
    w=.20+.10*np.clip(back,0,8); arm=.42*np.clip(back,0,40)**.86*.62   # crest line leaves the hull at an angle
    z+=.44*max(kick,.75)*np.exp(-((e-.10-arm*.85)/w)**2)*np.exp(-np.clip(back,0,99)/2.6)*(1/(1+np.exp(-(back+.12)/.07)))
    z+=.17*np.exp(-((e-.9-arm)/(w*1.8))**2)*np.exp(-np.clip(back-3,0,99)/9)*np.clip(back/4,0,1)*np.cos(np.clip(e-arm,-9,9)*2.2)
    z-=.07*np.exp(-(np.clip(e,0,9)/1.1)**2)*np.exp(-((s)/3.4)**2)          # trough amidships
    q=-(s+6.2); k=np.exp(-np.clip(q,0,99)/7)*(1/(1+np.exp(-(q+.3)/.25)))*np.exp(-(n/(1.0+.16*np.clip(q,0,60)))**2); z+=.11*k*np.cos(q*2*np.pi/3.4-.6); a2=.50+.34*np.clip(q,0,60); z+=.20*np.exp(-((a-a2)/(.38+.03*np.clip(q,0,60)))**2)*np.exp(-np.clip(q,0,99)/9)*(1/(1+np.exp(-(q+.2)/.3)))   # waves off the quarters
    return z*np.exp(-((np.clip(-e,0,9))/.5)**2)
_r=np.random.default_rng(21).normal(size=(1024,1024)); LUMP=sum(w*(lambda a:a/a.std())(gaussian_filter(_r,k,mode='wrap')) for k,w in((.9,.75),(2.6,.8),(8,.5)))/1.0; LUMP=np.clip(.5+.42*LUMP,0,2.2).astype(np.float32)
def lump(x,y,t): return map_coordinates(LUMP,[(x+V[0]*t)/.035%1024,(y+V[1]*t)/.035%1024],order=1,mode='wrap')
class Foam:
    """foam amount on a fixed grid round the ship; water streams through it"""
    X0,X1,Y0,Y1,R=-34.,46.,14.,112.,.10
    def __init__(s,mo): s.mo=mo; s.nx,s.ny=int((s.X1-s.X0)/s.R),int((s.Y1-s.Y0)/s.R); s.x,s.y=np.meshgrid(s.X0+np.arange(s.nx)*s.R,s.Y0+np.arange(s.ny)*s.R,indexing='ij')
    def run(s,last=NF,step=2,warm=9.,first=0):
        dt=step/FPS; F=np.zeros((s.nx,s.ny),np.float32); O=np.zeros_like(F); n0=-int(warm*FPS); rng=np.random.default_rng(7); dx=V[0]*dt/s.R; dy=V[1]*dt/s.R
        noise=gaussian_filter(rng.normal(size=(1024,1024)),1.6,mode='wrap'); noise/=noise.std(); noise2=gaussian_filter(rng.normal(size=(1024,1024)),6,mode='wrap'); noise2/=noise2.std()
        ii,jj=np.meshgrid(np.arange(s.nx),np.arange(s.ny),indexing='ij'); 
        for f in range(n0,last+1,step):
            t=t_of(f); yaw,kick=s.kick(f); a,b=ship_uv(s.x,s.y,yaw); hw=np.interp(a,_s,_hw); e=np.abs(b)-hw; po=PORT*math.cos(yaw)-FWD*math.sin(yaw)
            un=-SPEED*np.interp(a,_s,_dhw)*np.exp(-np.clip(e,0,99)/1.3)*np.sign(b)*dt/s.R; c=np.array([ii+dx-un*po[0],jj+dy-un*po[1]]); F=map_coordinates(F,c,order=1,mode='constant'); O=map_coordinates(O,c,order=1,mode='constant')
            if f%8==0: F=gaussian_filter(F,.45); O=gaussian_filter(O,.6)
            back=SB-a; inside=np.clip(1+e/.35,0,1)
            wx=((s.x+V[0]*t)/s.R).astype(int)%1024; wy=((s.y+V[1]*t)/s.R).astype(int)%1024; nz=noise[wx,wy]; n2=noise2[wx,wy]
            src=6.*np.clip(kick-.10,.15,2)*np.exp(-(np.clip(e-.05,-.3,9)/.45)**2)*np.exp(-np.clip(back,0,99)/1.5)*(back>-.3)*np.clip(1+.28*n2+.45*nz,0,3)
            src+=.9*kick*np.exp(-(np.clip(e,-.2,9)/.22)**2)*(np.abs(a)<6.7)*np.clip(.8+nz*.9+n2*.45,0,3)*.5
            arm=.26*np.clip(back,0,40)**.86; src+=2.2*kick*np.exp(-((e-.15-arm)/(.34+.07*np.clip(back,0,9)))**2)*np.exp(-np.clip(back,0,99)/5.)*(back>0)*np.clip(nz+.7,0,2)
            q=-(a+6.4); src+=1.3*np.exp(-(b/.8)**2)*np.exp(-(q/.9)**2)*np.clip(1+n2*.7,0,2); src+=1.6*np.exp(-((b-2.10)/.25)**2)*np.exp(-((a+5.75)/.35)**2)*np.clip(nz*.6+.8,0,2)
            a2=.50+.34*np.clip(q,0,60); src+=1.5*np.exp(-((np.abs(b)-a2+.05)/(.22+.03*np.clip(q,0,60)))**2)*np.exp(-np.clip(q,0,99)/6)*(q>-.3)*np.clip(.55+nz*.8+n2*.7,0,2.5)
            J=s.jac(t); src+=3.0*np.clip(.40-J+.05*n2,0,.4)*4
            F=np.clip(F*math.exp(-dt/1.5)+src*dt*3.2*np.clip(1+.5*nz,0,2),0,1.3)*inside; O=np.clip(O*math.exp(-dt/6.5)+F*dt*.32,0,1)
            if f>=first: np.savez_compressed(f'foam/{f:04d}.npz',F=(np.clip(F,0,1.27)*200).astype(np.uint8),O=(np.clip(O,0,1)*250).astype(np.uint8))
    def jac(s,t):   # wave steepness on a half-resolution grid is plenty for whitecaps
        _,J=ocean.at(t,s.x[::3,::3],s.y[::3,::3],which=(0,1,2),chop=1.15); i=np.minimum(np.arange(s.nx)/3,J.shape[0]-1.001); j=np.minimum(np.arange(s.ny)/3,J.shape[1]-1.001); return map_coordinates(J,np.meshgrid(i,j,indexing='ij'),order=1)
    def kick(s,f):
        k=int(np.clip(f,1,NF+20)); p=s.mo['pitch']; h=s.mo['heave']; i=lambda a,j:a[int(np.clip(j,1,len(a)-1))]
        vz=((i(h,k+1)+6.2*math.sin(-i(p,k+1)))-(i(h,k-1)+6.2*math.sin(-i(p,k-1))))*FPS/2 if f>1 else -.3*math.sin(f/FPS*2.0); return i(s.mo['yaw'],k),float(np.clip(1-1.1*vz,.35,2.0))
    def sample(s,G,x,y): return map_coordinates(G,[(x-s.X0)/s.R,(y-s.Y0)/s.R],order=1,mode='constant')
RIPS={'rip2':(ocean.TILES[2],2),'rip3':(ocean.TILES[3],3),'rip4':(ocean.RIP,None)}
def seamat():
    t=mat('sea'); w=t.attr('wpos','Vector'); foam=t.attr('foam'); old=t.attr('oldfoam'); ro=t.attr('rough'); hz=t.attr('hz'); far=t.attr('dist')
    # ripples below the mesh's reach come from the same wave model, as slope pictures updated every frame; the normal is turned to the side the eye can see
    gust=t.map(t.noise(w,.045,4,.55),.33,.67,.35,1.45); X,Y,_=t.sep(w); near=t.map(far,500,1700,1,0); sl=None
    for name,(T,k) in RIPS.items():
        im=bpy.data.images.new(name,T.N,T.N,float_buffer=True,alpha=False); im.colorspace_settings.name='Non-Color'; L=T.L; tx=t.n('TexImage',{'Vector':t.xyz(t.m2('DIVIDE',X,L),t.m2('DIVIDE',Y,L),0)},image=im,interpolation='Cubic' if T.N<1000 else 'Linear')
        wt=t.mul(near,gust if k is None else t.mul(t.attr(name),t.add(t.mul(gust,.5),.5))); v=t.n('VectorMath',{0:tx,'Scale':wt},operation='SCALE'); sl=v if sl is None else t.n('VectorMath',{0:sl,1:v},operation='ADD')
    sx,sy,_=t.sep(sl); geo=t.n('NewGeometry',out=None); vm=lambda op,a,b,out=0:t.n('VectorMath',{0:a,1:b},operation=op,out=out); n0=t.n('VectorMath',{0:vm('SUBTRACT',geo.outputs['Normal'],t.xyz(sx,sy,0))},operation='NORMALIZE'); I=geo.outputs['Incoming']; c=vm('DOT_PRODUCT',n0,I,1)
    flip=t.m2('SUBTRACT',t.m2('SQRT',t.add(t.mul(c,c),.0006)),c); nb=t.n('VectorMath',{0:vm('ADD',n0,t.n('VectorMath',{0:I,'Scale':flip},operation='SCALE'))},operation='NORMALIZE')
    deep=t.mix(t.map(hz,-.2,.95),(.0035,.0105,.0135),(.016,.050,.050)); ro2=t.m2('MAXIMUM',ro,.045)
    wat=t.n('BsdfPrincipled',{'Base Color':deep,'Roughness':ro2,'IOR':1.333,'Normal':nb})
    # foam: bubbles and lace
    f1=t.noise(w,5.2,10,.76,.5); vo=t.n('TexVoronoi',{'Vector':t.n('VectorMath',{0:w,1:t.n('VectorMath',{0:t.noise(w,3.,4,out=1),'Scale':.16},operation='SCALE')},operation='ADD'),'Scale':3.1},feature='DISTANCE_TO_EDGE'); vo2=t.n('TexVoronoi',{'Vector':w,'Scale':11.},feature='DISTANCE_TO_EDGE')
    lace=t.m2('MAXIMUM',t.map(vo,.0,.16,1,0),t.mul(t.map(vo2,.0,.16,1,0),.7)); lo=t.m2('SUBTRACT',.83,t.mul(t.m2('MINIMUM',foam,1.05),.38)); solid=t.map(t.add(f1,t.mul(lace,.15)),lo,t.add(lo,.09)); solid=t.mul(solid,t.map(foam,.03,.2))
    thin=t.mul(t.mul(t.map(old,.05,.6),lace),t.map(f1,.35,.62)); fm=t.m2('MAXIMUM',solid,t.mul(thin,.5),clamp=True); fm=t.mul(fm,.92)
    fo=t.n('BsdfPrincipled',{'Base Color':t.mix(t.map(f1,.32,.68),(.26,.25,.24),(.80,.77,.72)),'Roughness':.75,'Normal':t.bump(f1,.10,1.),'Subsurface Weight':0.})
    a=t.n('MixShader',{0:fm,1:wat,2:fo}); hzf=t.attr('veil'); return t.end(t.n('MixShader',{0:hzf,1:a,2:sky.haze(t)}))
class Sea:
    def __init__(s,mo,nc=1100,nr=1300,R0=9.,R1=7500.,fov=32.):
        s.mo=mo; s.nc,s.nr=nc,nr; az=np.radians(np.linspace(-fov/2+.6,fov/2+.6,nc)); r=np.geomspace(R0,R1,nr); s.A,s.Rr=np.meshgrid(az,r,indexing='ij'); s.x=(s.Rr*np.sin(s.A)).astype(np.float32); s.y=(s.Rr*np.cos(s.A)).astype(np.float32)
        cell=np.maximum(np.gradient(r)[None]*.5,s.Rr*(az[1]-az[0])); s.fade=[np.clip((l/cell-2.)/3.5,0,1)**.8 for l in ocean.LMIN]; s.fade[3]=np.clip((.55/cell-1.6)/3,0,1)
        nr_=np.clip(1-(s.Rr-500)/1200,0,1); nr_=nr_*nr_*(3-2*nr_); un=sum(T.slope*np.maximum(1-f**2-(nr_**2 if n>=2 else 0)*(1-f**2),0) for n,(T,f) in enumerate(zip(ocean.TILES,s.fade)))+ocean.RIP.slope*(1-nr_**2); s.rough=np.sqrt(np.sqrt(2*un+1e-6)).astype(np.float32); s.res={k:np.sqrt(1-s.fade[n]**2).astype(np.float32) for k,(T,n) in RIPS.items() if n is not None}; s.veil=(1-np.exp(-(s.Rr/1700)**1.35)).astype(np.float32); s.curv=-(s.Rr**2)/(2*6.371e6*1.16)
        s.F=Foam(mo) if mo else None; s.fm={}; s.last=None; s.o=None; s.mat=seamat()
    def prepare(s,frames):
        if not s.F: return
        def grid(k): z=np.load(f'foam/{k:04d}.npz'); return z['F'].astype(np.float32)/200,z['O'].astype(np.float32)/250
        for f in frames:
            k=max(1,f)
            if k%2==0 or k>=NF: s.fm[f]=grid(k//2*2); continue
            # foam is saved every second frame: meet in the middle, carried along with the water, or it would stutter
            A,B=grid(k-1),grid(k+1); d=V/FPS/s.F.R; i,j=np.meshgrid(np.arange(s.F.nx),np.arange(s.F.ny),indexing='ij'); s.fm[f]=tuple(np.clip(.5*map_coordinates(a,[i+d[0],j+d[1]],order=3)+.5*map_coordinates(b,[i-d[0],j-d[1]],order=3),0,1.3).astype(np.float32) for a,b in zip(A,B))
    def disp(s,f):
        d,_=ocean.at(t_of(f),s.x,s.y,fade=s.fade,chop=ocean.CHOP); 
        if not s.F: return d
        yaw,k=s.F.kick(f); near=s.Rr<130; b=np.zeros_like(s.x); b[near]=bow_wave(s.x[near]+d[near][:,0],s.y[near]+d[near][:,1],yaw,k); d[...,2]+=b; F=s.fm.get(f if isinstance(f,int) else int(round(f)),s.last)[0]; s.last=(F,); fx,fy=s.x+d[...,0],s.y+d[...,1]; q=np.clip(s.F.sample(F,fx,fy)-.12,0,1); yw=ship_uv(fx,fy,yaw); q=q*(1/(1+np.exp(((np.abs(yw[1])-np.interp(yw[0],_s,_hw))-5.5)/.5))); m=q>.004; d[m,2]+=.085*q[m]**1.2*lump(fx[m],fy[m],t_of(f)); return d
    def ripples(s,f):
        for k,(T,n) in RIPS.items(): a,b=ocean.slopes(T,t_of(f)); px=np.ones((T.N*T.N,4),np.float32); px[:,0]=a.T.ravel(); px[:,1]=b.T.ravel(); px[:,2]=0; im=bpy.data.images[k]; im.pixels.foreach_set(px.ravel()); im.update()
    def set(s,f):
        s.ripples(f)
        d=s.disp(f); d2=s.disp(f+.5); vel=(d2-s.disp(f-.5))*FPS; vel[...,0]-=V[0]; vel[...,1]-=V[1]; P=np.stack([s.x+d[...,0],s.y+d[...,1],d[...,2]+s.curv],-1); t=t_of(f); wp=np.stack([s.x+V[0]*t,s.y+V[1]*t,d[...,2]*1.6+t*.10],-1)
        if s.F: F,O=s.fm[f]; F,O=s.F.sample(F,P[...,0],P[...,1]),s.F.sample(O,P[...,0],P[...,1])
        else: F=O=np.zeros_like(s.x)
        A=dict(wpos=wp,velocity=vel,foam=F,oldfoam=O,hz=d[...,2]); ch=lambda a:np.ascontiguousarray(a.reshape(-1,3) if a.ndim==3 else a.ravel(),np.float32)
        if s.o is None: A.update(**s.res,rough=s.rough,veil=s.veil,dist=s.Rr); s.o=obj('sea',ch(P),gridfaces(s.nc,s.nr,flip=True),s.mat,attrs={k:ch(v) for k,v in A.items()})
        else:
            me=s.o.data; me.vertices.foreach_set('co',ch(P).ravel())
            for k,v in A.items(): me.attributes[k].data.foreach_set('vector' if v.ndim==3 else 'value',ch(v).ravel())
            me.update()

if __name__=='__main__':
    import motion,time; os.makedirs('foam',exist_ok=True); t=time.time(); F=Foam(motion.ship_motion()); F.run(); print('foam done',round(time.time()-t),'s')
