"""The barber's things: bronze spring shears and a bone comb on folded linen, a small bronze bowl behind."""
import bpy, math, numpy as np
from util import *; import mats, room, things, dress, cloth
from gold import Gild, gild
def sweep(C,A,B,m=28,pw=.55,up=(0,0,1)):
    """strip along C with half width A (in the plane) and B (along z), rounded-rectangle section"""
    T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N=np.cross(np.asarray(up,float),T); N/=np.linalg.norm(N,axis=1)[:,None]; U=np.cross(T,N); a=np.linspace(0,2*np.pi,m,endpoint=False); sq=lambda x: np.sign(x)*np.abs(x)**pw; V=C[:,None]+(A[:,None]*sq(np.cos(a)))[...,None]*N[:,None]+(B[:,None]*sq(np.sin(a)))[...,None]*U[:,None]; v=V.reshape(-1,3); n=len(C); f=gridfaces(n,m,wrap=True); k=len(v); v=np.r_[v,C[:1],C[-1:]]; j=np.arange(m); return v,np.r_[f,np.stack([np.full(m,k),(j+1)%m,j,j],-1),np.stack([np.full(m,k+1),k-m+j,k-m+(j+1)%m,k-m+(j+1)%m],-1)]
def shears(q=1.):
    b=Bag()
    for s in(1,-1):
        th=np.linspace(0,2.45,40); r=.0175; bow=np.c_[-.030-r*np.cos(th)*1.05,s*r*np.sin(th)*1.0,0*th]; arm=np.array([(-.004,s*.0088,0),(.020,s*.0100,0),(.045,s*.0088,0),(.062,s*.0070,s*.0007),(.085,s*.0052,s*.0011),(.120,s*.0030,s*.0011),(.155,s*.0008,s*.0011)]); C=bez(np.r_[bow[::4],arm],int(420*q)); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; x=C[:,0]; bl=sst(x,.050,.066); past=L>.05
        A=np.interp(L,[0,.03,.05,.075],[.0010,.0011,.0014,.0026]); A=A*(1-bl)+bl*(.0098*np.clip((.1575-x)/.090,0.02,1)**.62); B=np.interp(L,[0,.03,.05,.075],[.0062,.0060,.0052,.0033])*(1-bl)+bl*(.0010*np.clip((.170-x)/.09,.35,1)); C[:,1]+=s*bl*(A*.45-.0012); v,f=sweep(C,A,B,int(40*q)); v+=np.stack([noise3(v,45,330+i,3) for i in range(3)],1)*[.0002,.0003,.0003]; b.add(v,f)
    return b
def bronze2(G,name='workbronze'):
    n=mat(name); p=mats.P(n); a=n.noise(p,55,6,.68); b=n.noise(p,420,5,.7); pt=n.t.nodes.new('ShaderNodeNewGeometry').outputs['Pointiness']; c=n.mix(n.map(a,.34,.66),(.58,.33,.135,1),(.33,.17,.072,1)); c=n.mix(n.map(n.add(n.mul(a,.7),n.mul(b,.4)),.60,.74),c,(.060,.036,.022,1)); c=n.mix(n.mul(n.map(pt,.515,.56),.75),c,(.72,.45,.20,1)); gr=n.mul(n.map(n.noise(n.vmap(p,(4,1,2)),38,6,.72),.60,.70),.55); c=n.mix(gr,c,(.10,.155,.110,1)); st=n.noise(n.vmap(p,scale=(1,1,1)),900,3,.7)
    H=n.add(n.add(n.mul(b,.00016),n.mul(a,.0005)),n.mul(st,.00003)); return gild(n,mats.pbsdf(n,Base_Color=c,Metallic=n.m2('SUBTRACT',.97,n.mul(gr,.9)),Roughness=n.add(n.add(.24,n.mul(n.map(a,.35,.7),.26)),n.add(n.mul(gr,.35),n.mul(n.m2('SUBTRACT',b,.5),.22))),Normal=n.bump(H,1.)),G,n.mul(H,.7),hammer=.5,rough=.08,flat=(.40,.22,.09))
def comb(q=1.):
    rng=np.random.default_rng(6); b=Bag(); L,W=.086,.026; x=np.linspace(-L/2,L/2,200)[:,None]; t=np.linspace(0,2*np.pi,60,endpoint=False)[None]; sq=lambda c,p: np.sign(c)*np.abs(c)**p; ex=np.abs(x)/(L/2); th=.0023*(1-ex**10*.75); y0=.0045*(1-(x/(L/2))**2); Y=(W/2+y0/2)*(1-.03*ex**14)*sq(np.cos(t),.35)+y0/2; Z=th*sq(np.sin(t),.55); v=np.stack([x+0*t,Y,Z],-1).reshape(-1,3); f=gridfaces(200,60,wrap=True); k=len(v); v=np.r_[v,[[-L/2,0,0],[L/2,0,0]]]; j=np.arange(60); f=np.r_[f,np.stack([np.full(60,k),(j+1)%60,j,j],-1),np.stack([np.full(60,k+1),k-60+j,k-60+(j+1)%60,k-60+(j+1)%60],-1)]; b.add(v,f,tooth=0)
    n=27
    for i in range(n):
        xx=-L/2+.0055+(L-.011)*i/(n-1)+rng.normal(0,.00012); wd=.00118*(1 if 0<i<n-1 else 1.7); l=.030*rng.uniform(.985,1.01); 
        if i in(19,): l*=.42
        s=np.linspace(0,1,26); C=np.c_[xx+0*s+rng.normal(0,.0004)*s**2,-W/2+.002-l*s,0*s+rng.normal(0,.0003)*s**2]; e=np.clip(1-((s-.86)/.14).clip(0)**2,.04,1)**.5; v,f=sweep(C,wd*(1-.25*s)*e,.0019*(1-.45*s)*e,14,.7); b.add(v,f,tooth=s.repeat(14).tolist()+[0,1])
    return b
def bone(G):
    n=mat('bone'); p=mats.P(n); u=n.attr('loc','Vector'); s=n.sep(u); a=n.noise(p,60,5,.62); st=n.noise(n.vmap(u,scale=(260,22,260)),1.,5,.7); c=n.mix(n.map(a,.3,.7),(.55,.41,.25,1),(.68,.55,.37,1)); c=n.mix(n.mul(n.map(st,.54,.72),.55),c,(.42,.29,.16,1)); 
    d=0                       # ring and dot marks cut with a drill, dirt settled in them
    for k in range(5): q=n.m2('SQRT',n.add(n.m2('POWER',n.add(s[0],.030-.015*k),2.),n.m2('POWER',n.add(s[1],-.0025),2.))); d=n.m2('MAXIMUM',d,n.m2('MAXIMUM',n.map(n.m2('ABSOLUTE',n.add(q,-.0036)),.00025,.0005,1,0),n.map(q,.0007,.0010,1,0)))
    for y in(-.0090,.0118): d=n.m2('MAXIMUM',d,n.map(n.m2('ABSOLUTE',n.add(s[1],-y)),.0002,.00040,1,0))
    d=n.mul(d,n.m2('SUBTRACT',1,n.map(n.attr('tooth'),.0,.01))); c=n.mix(n.mul(d,.8),c,(.12,.070,.035,1)); c=n.mix(n.mul(n.map(n.attr('tooth'),.12,.0),n.map(n.attr('tooth'),.0,.001)),c,(.35,.24,.13,1)); H=n.add(n.mul(st,-.00016),n.mul(d,-.0005)); return gild(n,mats.pbsdf(n,Base_Color=c,Roughness=n.add(.34,n.mul(a,.2)),Normal=n.bump(H,1.),Subsurface_Weight=.22,Subsurface_Radius=(.003,.0018,.0010),Subsurface_Scale=1.),G,H,hammer=.2,rough=.05,flat=(.72,.62,.45))
def build(O,q):
    room.build(O); room.table(0); dress.boards_old(seed=8); warm=O.get('warm','0')=='1'; O.setdefault('ev','.55'); G=Gild('shears',(.05,-.25,.03),.30,0.)
    M=cloth.material('linenfold',sheen=.0,colour=(.52,.455,.350),pitch=.00075); at=(-.012,-.190,.0004); o=cloth.folded('foldlinen',.255,.165,M,layers=4,gap=.0046,seed=7,res=.0016/max(q,.5),at=at,rotz=-.16); from scipy.spatial import cKDTree
    n=len(o.data.vertices); v=np.empty(n*3,np.float32); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3)@rot((0,0,1),-.16).T+at
    def rest(V,sink=.0004):
        """lay a stiff thing on whatever is under it"""
        T=cKDTree(v[:,:2]); I=np.random.default_rng(0).choice(len(V),1200); h=np.array([v[j,2].max() if len(j) else 0. for j in T.query_ball_point(V[I][:,:2],.0022)]); return V+[0,0,np.percentile(h-V[I][:,2],97)-sink]
    b=shears(q); V=rest(things.place(b.verts(),(-.055,-.212,0),.33)); b.V=[V.astype(np.float32)]; b.F=[np.concatenate(b.F)]; b.A={}; b.make('shears',bronze2(G))
    b=comb(q); loc=b.verts(); V=things.place(loc@rot((1,0,0),-.03).T,(.095,-.262,0),-.52); V=rest(V,.0002); o=obj('comb',V,np.concatenate(b.F),bone(G),attrs=dict(tooth=np.concatenate(b.A['tooth']),loc=loc))
    bw=bez([(.001,.0),(.018,.0005),(.036,.012),(.048,.034),(.0505,.040),(.0485,.0405),(.0455,.034),(.034,.0145),(.016,.004),(.001,.0035)],int(200*q)); w,f=lathe(bw,int(360*q),.02,5); w+=np.stack([noise3(w,40,340+i,2) for i in range(3)],1)*.0006; obj('bowl',things.place(w,(.125,-.045,-.0004),0),f[:,::-1],bpy.data.materials['workbronze']); wa,f=lathe([(1e-4,.0275),(.0432,.0275)],90); n=mat('water'); n.end(mats.pbsdf(n,Base_Color=(.75,.85,.85,1),Roughness=.02,IOR=1.333,Transmission_Weight=1.,Normal=n.bump(n.mul(n.noise(mats.P(n),40,2),.0002),1.))); obj('water',things.place(wa,(.125,-.045,-.0004),0),f[:,::-1],n.m)
    rng=np.random.default_rng(12); B=Bag()                       # a few cut hairs, dark, short
    for k in range(46): x,y=rng.normal(.045,.045),rng.normal(-.262,.022); L=rng.uniform(.006,.022); a=rng.uniform(0,6.3); s=np.linspace(-.5,.5,9)[:,None]; cv=rng.normal(0,.6); C=np.c_[x+L*(s*math.cos(a)-cv*s*s*math.sin(a)),y+L*(s*math.sin(a)+cv*s*s*math.cos(a)),0*s]; t,f,_=tube(C,.000045,5,cap=False); T=cKDTree(v[:,:2]); j=T.query_ball_point([x,y],.004); B.add(t+[0,0,(v[j,2].max() if j else .0)+.0003],f)
    n=mat('hair'); n.end(mats.pbsdf(n,Base_Color=(.030,.020,.013,1),Roughness=.4)); B.make('hairs',n.m)
    if warm: dress.sun((3.1,-1.35,-1.25))
    else: dress.sun((3.1,-1.45,-1.35),float(O.get('sun',5.0)),(1.,.90,.78)); dress.scale_fill(1.5,only=('sky1','court1','court2'),tint=(.72,.84,1.)); 
    bpy.data.objects['bounce'].data.energy*=.4
