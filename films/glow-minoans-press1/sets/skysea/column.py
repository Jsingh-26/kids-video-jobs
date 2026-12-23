"""The ash column as a true volume (vol.c does the marching). Heads of ash at six sizes, eroded skin, soft hanging underside, falling ash, low white surges round the foot, air in front, optional lightning. Units: km. Baked to a far picture with alpha that the sky and the sea use.
usage: column.py KIND LIGHT [phase=full|early|late] [w=2400] [lightning=0|1] [time=0] [win=az0,az1,el0,el1] [out=file.exr] [threads=4] [seed=1]
KIND ship30 or crete. time = time-lapse seconds: the heads climb and roll (0.9 km per unit), for a boiling sequence."""
import numpy as np, math, sys, os, time, ctypes, subprocess, json, hashlib
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter
HERE=os.path.dirname(os.path.abspath(__file__)); RE=6371*1.16
KIND={ # D distance to vent; up/down: umbrella reach upwind (left), downwind (right); near/away: toward the camera, away from it; win: the picture, degrees
 'ship30':dict(D=30.,top=29.,up=15.,down=23.,near=11.5,away=15.,lean=3.2,win=(-50,50,-1.0,64)),
 'crete': dict(foot=1.55,D=115.,top=28.3,up=15.,down=33.,near=12.,away=14.,lean=5.5,win=(-20,34,-1.,22)),
}
PHASE={ # trunk width, reach, top, soft edge, fallout, surge, haze
 'early':dict(seed=3.,trunk=.62,reach=(.62,.52,.72,.72),top=27.5,fall=.0,surge=.0,thick=1.9,hz=1.),
 'full': dict(seed=3.,trunk=.92,reach=(1,1,1,1),top=29.,fall=.0045,surge=0.,thick=2.5,hz=1.),        # before the sea gets into the vent: no white collar
 'ring': dict(seed=3.,trunk=.92,reach=(1,1,1,1),top=29.,fall=.0045,surge=1.,thick=2.5,hz=1.),        # sea water in the vent: low white ring at the foot
 'late': dict(trunk=1.12,reach=(2.6,2.4,4.6,1.7),top=29.5,fall=.012,surge=1.25,thick=2.7,hz=.62,win=(-62,62,-1.,89.5)),
}
#                 z(km) r(km)
PROF=np.array([(0,1.9),(1.2,1.75),(3.2,2.3),(6.4,3.3),(10.,4.1),(13.8,4.7),(17.2,5.3),(20.4,6.2),(22.8,7.8),(24.6,10.5),(30,12.),(40,12.)])
ALB=((.60,.525,.475),(.93,.865,.815))      # darkest and palest ash: grey-brown to cream-pink
class Par(ctypes.Structure): _fields_=[(k,ctypes.c_float) for k in 'D top up down near_ away lean trunk soft sigT sigU seed time surge fall hz re under umbthick ragged'.split()]
def lib():
    so=os.path.join(HERE,'vol.so'); src=os.path.join(HERE,'vol.c')
    for d in (HERE,'/tmp'):
        so=os.path.join(d,'vol_%s.so'%hashlib.md5(open(src,'rb').read()+os.uname().nodename.encode()).hexdigest()[:8])
        if os.path.exists(so): break
        try: subprocess.run(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC',src,'-o',so,'-lm'],check=True); break
        except Exception as e: print('compile',e)
    return ctypes.CDLL(so)
def path(kind,light,phase='full',win=None,time=0.): return os.path.join(HERE,'baked',f'col_{kind}_{light}_{phase}'+(f'_t{time:g}' if time else '')+('' if win is None else '_w'+'_'.join('%g'%v for v in win))+'.exr')
def window(kind,phase): return PHASE[phase].get('win') if kind=='ship30' and 'win' in PHASE[phase] else KIND[kind]['win']
def bolts(seed,K,trunk):
    """a few short forked discharges inside and along the near side of the trunk: x0 y0 z0 x1 y1 z1 width power"""
    r=np.random.default_rng(seed+3); out=[]; R=lambda z:float(np.interp(z,PROF[:,0],PROF[:,1]))*trunk; cx=lambda z:K['lean']*(z/28)**1.8
    def walk(p,d,n,st,wd,pw,lev):
        for i in range(n):
            d=d+r.normal(size=3)*.40; d/=np.linalg.norm(d); q=p+d*st*r.uniform(.5,1.4); z_=min(max(q[2],.6),19.); rr=math.hypot(q[0]-cx(z_),q[1]); s_=np.clip(rr,R(z_)*.98,R(z_)*1.10)/rr; q=np.array([cx(z_)+(q[0]-cx(z_))*s_,q[1]*s_,z_]); out.append((*p,*q,wd,pw)); 
            if lev<2 and r.random()<.17: walk(q,d+r.normal(size=3)*.6,int(n*.4),st*.75,wd*.65,pw*.45,lev+1)
            p=q; pw*=.985
    z,a,n_=((9.4,-.22,15),(13.4,.34,12),(5.6,.10,10))[seed%3]; rr=R(z)*1.2; walk(np.array([cx(z)+rr*math.sin(a),-rr*math.cos(a),z]),np.array([.75*r.normal(),-.05,-.8]),n_,.30,.009,1.,0)
    return np.array(out,np.float32)
def dirs(light):
    """26 directions with the sky's own colour from each"""
    import sky; a=sky.pixels(sky.bake(light))[...,:3]; h,w,_=a.shape; D=np.array([(x,y,z) for x in(-1,0,1) for y in(-1,0,1) for z in(-1,0,1) if (x,y,z)!=(0,0,0)],float); D/=np.linalg.norm(D,axis=1)[:,None]; up=D[:,2]>-.01; avg=a[h//2+4:].mean((0,1)); C=[]
    for d in D:
        el=max(math.asin(d[2]),.06); az=math.atan2(d[0],d[1]); i=int((el/math.pi+.5)*h); j=int((az/(2*math.pi)+.5)*w); jj=np.arange(j-w//16,j+w//16)%w; s=a[max(h//2+2,i-h//16):i+h//16][:,jj].mean((0,1)); C.append(s if d[2]>-.01 else avg*np.array([.28,.31,.34]))
    return D.astype(np.float32),(np.array(C)/len(D)).astype(np.float32)
def compute(kind,light,phase='full',w=2400,win=None,time_=0.,lightning=0,seed=None,threads=4,lseed=0,soft=None):
    import sky; from cfg import LIGHTS; seed=float(os.environ.get('COL_SEED',PHASE[phase].get('seed',1.) if kind=='ship30' else 1.)) if seed is None else seed; L=LIGHTS[light]; Lb=lib(); K=dict(KIND[kind]); H=PHASE[phase]; win=win or window(kind,phase); far=K['D']>60; rc=H['reach']; os.environ['OMP_NUM_THREADS']=str(threads); Lb.omp_set_num_threads(int(threads))
    P=Par(K['D'],H['top']-(3.2 if far else 0),K['up']*rc[0],K['down']*rc[1],K['near']*rc[2],K['away']*rc[3],K['lean'],H['trunk'],soft or (1.9 if far else 1.),9.,2.6,seed,time_,H['surge']*(.45 if far else 1),H['fall']*(1.5 if far else 1),L['haze']*(1.12 if far else 1.)*H['hz'],RE,0,H['thick'],.15)
    F=lambda a:np.ascontiguousarray(a,np.float32); p=lambda a:a.ctypes.data_as(ctypes.POINTER(ctypes.c_float)); zz=np.arange(513)[:512]/12.8; pr=F(PchipInterpolator(PROF[:,0],PROF[:,1])(zz)*(1+(K.get('foot',1.)-1)*np.exp(-(zz/3.6)**1.5))); X=1.3; big=max(P.up,P.down,P.near_)
    box=F([-min(P.up*X+4,60),-min(P.near_*X+3,48),-.2,min(P.down*X+7,66),min(P.away*X+3,34),P.top+2.6,.17 if big<40 else .24]); E,avg,hz=sky.measure(light); sunc=np.array(L['sun'])/np.dot(L['sun'],sky.LUM); Es=max(L['ratio'],0)*np.dot(E,sky.LUM)/max(math.sin(math.radians(max(L['el'],1.5))),.05); S=F(sky.sundir(L)); sc=F(sunc*Es); D,R=dirs(light)
    t0=time.time(); Lb.setup(ctypes.byref(P),p(pr),p(box),p(S),len(D),p(D),p(F(R*np.array(L.get('amb',(.93,1.,1.10)))))); t1=time.time(); h=int(round(w*(win[3]-win[2])/(win[1]-win[0]))); out=np.zeros((h,w,4),np.float32); lit=np.zeros((h,w,3),np.float32); wn=F(np.radians(win)); B=bolts(lseed,K,H['trunk']) if lightning else np.zeros((0,8),np.float32); lum=float(np.dot(avg,sky.LUM)); bc=F(np.array([.80,.80,2.5])*lum*float(lightning)*26)
    Lb.render(w,h,p(wn),p(sc),p(S),len(B),p(F(B)) if len(B) else None,p(bc),p(out),p(lit),0,h,p(F(np.array(ALB).ravel()))); print('column %s %s %s %dx%d light %.0fs march %.0fs'%(kind,light,phase,w,h,t1-t0,time.time()-t1),flush=True); return out,lit
def save(a,f):
    import bpy; h,w,c=a.shape; b=np.ones((h,w,4),np.float32); b[...,:c]=a; sc=bpy.context.scene; n=bpy.data.images.new('s',w,h,float_buffer=True,alpha=True); n.colorspace_settings.name='Linear Rec.709'; n.alpha_mode='PREMUL'; n.pixels.foreach_set(b.ravel()); sc.view_settings.view_transform='Raw'; s=sc.render.image_settings; s.file_format='OPEN_EXR'; s.color_mode='RGBA'; s.color_depth='16'; s.exr_codec='ZIP'; n.save_render(f,scene=sc); bpy.data.images.remove(n)
def bake(kind,light,phase='full',w=2400,win=None,time_=0.,lightning=0,threads=4,out=None,force=False,**k):
    """makes the picture if it is missing or its numbers changed; returns (column file, lightning file or None)"""
    from cfg import LIGHTS; f=out or path(kind,light,phase,win,time_); key=hashlib.md5(json.dumps([KIND[kind],PHASE[phase],PROF.tolist(),ALB,LIGHTS[light],time_,k,open(os.path.join(HERE,'vol.c')).read()],default=str,sort_keys=True).encode()).hexdigest()[:10]; kf=f[:-4]+'.key'; g=f[:-4]+'_bolt.exr'
    old=open(kf).read().split() if os.path.exists(kf) else ['',0,0]
    if not force and os.path.exists(f) and (old[0]==key and int(old[1])>=w or os.environ.get('COL_KEEP')) and (not lightning or os.path.exists(g) and int(old[2])): return f,(g if lightning else None)
    a,l=compute(kind,light,phase,w,win,time_,lightning,threads=threads,**k); save(a,f)
    if lightning: save(l/float(lightning),g)
    open(kf,'w').write(f'{key} {w} {int(bool(lightning))}'); return f,(g if lightning else None)
if __name__=='__main__':
    O=dict(a.split('=',1) for a in sys.argv[3:]); win=tuple(float(v) for v in O['win'].split(',')) if 'win' in O else None
    print(bake(sys.argv[1],sys.argv[2],O.get('phase','full'),int(O.get('w',2400)),win,float(O.get('time',0)),float(O.get('lightning',0)),int(O.get('threads',4)),out=O.get('out'),force=True))
