"""Foregrounds: dark wet volcanic rocks (shore) and a sand and pebble beach (crete). Both give the sea a ground height, so water thins out and foams at the edge."""
import numpy as np, math, bpy
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from util import *; from cfg import *; import nz
class Grid:
    """height map z(x,y), sampled anywhere"""
    def __init__(s,x0,x1,y0,y1,r): s.x0,s.y0,s.r=x0,y0,r; s.nx=int((x1-x0)/r); s.ny=int((y1-y0)/r); s.x,s.y=np.meshgrid(x0+np.arange(s.nx)*r,y0+np.arange(s.ny)*r,indexing='ij')
    def at(s,G,x,y,cval=-9.): return map_coordinates(G,[(x-s.x0)/s.r,(y-s.y0)/s.r],order=1,mode='constant',cval=cval)
# ---------- rocks
def facets(P,c,seed,k=.55,jit=.95):
    """broken faces: every patch of size c is a flat, tilted plane of its own, so edges between patches are sharp; units of length"""
    from scipy.spatial import cKDTree
    Q=P.reshape(-1,3); lo=np.floor(Q.min(0)/c)-1; hi=np.ceil(Q.max(0)/c)+2; g=np.stack(np.meshgrid(*[np.arange(a,b) for a,b in zip(lo,hi)],indexing='ij'),-1).reshape(-1,3); r=np.random.default_rng(seed); pts=(g+.5+(r.random(g.shape)-.5)*jit)*c; n=r.normal(size=pts.shape)*np.array([1,1,.8]); n/=np.linalg.norm(n,axis=1)[:,None]; off=r.normal(size=len(pts))*.17*c
    d,i=cKDTree(pts).query(Q,k=2,workers=2); i0=i[:,0]; return (((Q-pts[i0])*n[i0]).sum(1)*k+off[i0]).reshape(P.shape[:-1]).astype(np.float32),((d[:,1]-d[:,0])/c).reshape(P.shape[:-1]).astype(np.float32)
def rock(seed,size,n=300,flat=.62,smooth=False):
    """one lava block: cut by planes, broken at three sizes, cracks, chipped edges, pits; returns grid verts"""
    i=np.linspace(0,np.pi,n); m=2*n; j=np.linspace(0,2*np.pi,m,endpoint=False); B=np.stack([np.sin(i)[:,None]*np.cos(j)[None],np.sin(i)[:,None]*np.sin(j)[None],np.broadcast_to(np.cos(i)[:,None],(n,m))],-1).astype(np.float32); r=np.random.default_rng(seed)
    N=r.normal(size=(20,3)); N/=np.linalg.norm(N,axis=1)[:,None]; D=r.uniform(.60,1.0,20); W=B+.10*np.stack([nz.fbm(B,.9,3,.5,seed=11+k+seed) for k in range(3)],-1); rad=np.min(np.where((W@N.T)>.08,D/np.maximum(W@N.T,.08),9),-1); rad=np.minimum(rad,1.25); P=B*rad[...,None]
    S=np.array([size*r.uniform(.9,1.35),size*r.uniform(.8,1.15),size*flat*r.uniform(.85,1.15)]); P=(P*S).astype(np.float32); o=seed*13.7
    if smooth: P=np.stack([gaussian_filter(P[...,c],2.5*n/40,mode=('nearest','wrap')) for c in range(3)],-1); return P.astype(np.float32),0*P[...,0]
    NN=nz.gridnormals(P,sm=5*n/300); V=P+o; V=V+.05*size*np.stack([nz.fbm(V,.5*size,4,.55,seed=k+3) for k in range(3)],-1); d=.05*size*nz.fbm(V,.9*size,3,.5,seed=1); crack=np.zeros_like(d); cell=np.maximum(np.linalg.norm(np.gradient(P,axis=0),axis=-1),np.linalg.norm(np.roll(P,-1,1)-P,axis=-1)); cell=gaussian_filter(cell,2)       # fine breaks fade out where the mesh is stretched, or they turn into ribs
    for c,k,w in ((.50*size,.25,.020),(.20*size,.24,.010),(.075*min(size,1.4),.26,.0)):
        f,e=facets(V,c,seed*7+int(c*991),k); fa=np.clip((c/np.maximum(cell,1e-4)-2.5)/3.5,0,1); d+=f*fa; crack+=fa*w*np.exp(-(e/.06)**2)*np.clip(nz.noise(V,c*2.2,3)+.4,0,1.2)*min(size,1.6)
    d=gaussian_filter(d,.5,mode=('nearest','wrap'))
    d-=crack; d+=.012*nz.fbm(V,.10,4,.62,seed=4); b=nz.cells(V,.034,5+seed,k=1,var=.7)[0].reshape(d.shape); pit=np.clip(.36-b,0,.4)*np.clip(.5+1.1*nz.noise(V,.45,6),0,1.5); d-=.036*pit; P=P+NN*np.clip(d,-.22*size,.26*size)[...,None]; P[0]=P[0].mean(0); P[-1]=P[-1].mean(0); return P.astype(np.float32),pit.astype(np.float32)
def limemat(wetline=.15):
    """pale weathered limestone of the Cretan shore, darker where the water reaches"""
    t=mat('limerock'); g=t.n('NewGeometry',out=None); p=g.outputs['Position']; z=t.sep(p)[2]; n1=t.noise(p,1.3,8,.62); n2=t.noise(p,8.,8,.68); n3=t.noise(p,50.,6,.7); c=t.mix(t.map(t.add(t.mul(n1,.6),t.mul(n2,.4)),.36,.66),(.27,.235,.19),(.52,.475,.40)); c=t.mix(t.map(n3,.35,.6,.45,0),c,(.17,.145,.115)); c=t.mix(t.mul(t.map(t.noise(p,.7,5,.6),.55,.7),.5),c,(.42,.27,.16)); wet=t.map(t.add(z,t.mul(t.add(n1,-.5),.5)),wetline-.15,wetline+.12,1,0); c=t.mix(t.mul(wet,.70),c,(.055,.050,.036)); vz=t.n('TexVoronoi',{'Vector':p,'Scale':34.}); h=t.add(t.add(t.mul(n2,.8),t.mul(n3,.4)),t.mul(t.map(vz,.08,.4),.4)); return t.end(t.n('BsdfPrincipled',{'Base Color':c,'Roughness':t.map(wet,0,1,.92,.40),'Normal':t.bump(h,.028,1.)}))
def rockmat(wetline=.35):
    t=mat('lava'); g=t.n('NewGeometry',out=None); p=g.outputs['Position']; z=t.sep(p)[2]; n1=t.noise(p,1.1,8,.62); n2=t.noise(p,7.,8,.68); n3=t.noise(p,46.,6,.7); up=t.sep(g.outputs['Normal'])[2]; pt=t.n('NewGeometry',out='Pointiness')
    c=t.mix(t.map(t.add(t.mul(n1,.6),t.mul(n2,.4)),.36,.66),(.028,.025,.024),(.110,.095,.085)); c=t.mix(t.mul(t.map(t.noise(p,.55,5,.6),.54,.70),.7),c,(.135,.052,.034)); c=t.mix(t.map(n3,.50,.72,0,.55),c,(.17,.155,.14)); c=t.mix(t.mul(t.map(up,.35,.85),t.map(n2,.42,.62,0,.55)),c,(.21,.185,.155))      # dust and salt on top
    vz=t.n('TexVoronoi',{'Vector':p,'Scale':55.}); vz2=t.n('TexVoronoi',{'Vector':p,'Scale':21.}); wet=t.map(t.add(z,t.mul(t.add(n1,-.5),.55)),wetline-.22,wetline+.10,1,0); alg=t.map(t.add(z,t.mul(t.add(n2,-.5),.5)),-.02,.22,1,0); c=t.mix(t.mul(wet,.72),c,t.mix(.72,c,(.004,.004,.004))); c=t.mix(t.mul(alg,.75),c,(.030,.034,.012)); c=t.mix(t.mul(t.map(t.noise(p,30.,3,.5),.58,.66),t.map(z,.0,.35,.55,0)),c,(.30,.28,.24))      # barnacles
    damp=t.map(t.add(z,t.mul(t.add(n1,-.5),.9)),wetline,wetline+.55,1,0); c=t.mix(t.mul(damp,.35),c,t.mix(.6,c,(.01,.009,.009))); ro=t.add(t.map(wet,0,1,.93,.42,smooth=False),t.mul(t.add(n3,-.5),.30)); h=t.add(t.add(t.mul(n2,.7),t.mul(n3,.45)),t.add(t.mul(t.map(vz,.10,.42),.35),t.mul(t.map(vz2,.05,.35),.45))); return t.end(t.n('BsdfPrincipled',{'Base Color':c,'Roughness':ro,'IOR':1.45,'Coat Weight':t.mul(wet,.28),'Coat Roughness':.16,'Coat IOR':1.33,'Normal':t.bump(h,.030,1.)}))
ROCKS=[ # x, y, z, size, seed, flat
 (-2.6,5.2,-.10,1.50,41,.58),(-.95,4.0,-.28,.85,2,.55),(-4.7,8.3,-.10,1.75,44,.60),(1.6,4.6,-.42,.80,4,.6),(2.9,6.3,-.30,1.15,5,.66),(4.9,8.6,-.10,1.6,6,.62),(.35,3.1,-.40,.62,7,.6),(-2.9,3.0,-.2,.75,8,.6),(3.3,4.1,-.42,.72,9,.6),(-6.8,12.5,.0,2.4,10,.75),(6.9,12.5,-.35,1.5,11,.6),(1.0,8.8,-.62,.9,12,.6),(-1.4,8.0,-.52,.8,13,.6),(3.2,11.8,-.75,1.1,14,.6),(-3.4,14.5,-.6,1.1,15,.6),(9.6,17.,-.55,1.8,16,.6),(2.1,2.9,-.38,.55,17,.6),(-1.6,2.6,-.33,.55,18,.55),(-9.5,20.,-.3,2.6,19,.7),(4.3,3.0,-.3,.8,20,.6)]
def rocks(q=1.):
    m=rockmat(); G=Grid(-16,16,0,30,.05); H=np.full(G.x.shape,-9.,np.float32); r=np.random.default_rng(3); L=list(ROCKS)
    for k in range(70):        # small stones between
        x,y=r.uniform(-5,5),r.uniform(2.2,9); L.append((x,y,r.uniform(-.55,-.28),r.uniform(.16,.40),100+k%9,.7))
    memo={}
    for x,y,z,s,sd,fl in L:
        if sd<100: P,pit=rock(sd,s,int((300 if s>.8 else 170)*q),fl)
        else:
            if sd not in memo: memo[sd]=rock(sd,.28,int(76*q),fl)
            P=memo[sd][0]*(s/.28)
        a=sd*2.4+x; c_,s_=math.cos(a),math.sin(a); P=np.stack([P[...,0]*c_-P[...,1]*s_+x,P[...,0]*s_+P[...,1]*c_+y,P[...,2]+z],-1); obj('rock',P.reshape(-1,3),gridfaces(P.shape[0],P.shape[1],wrap=True),m)
        i=((P[...,0]-G.x0)/G.r).astype(int).ravel(); j=((P[...,1]-G.y0)/G.r).astype(int).ravel(); ok=(i>=0)&(i<G.nx)&(j>=0)&(j<G.ny); np.maximum.at(H,(i[ok],j[ok]),P[...,2].ravel()[ok])
    bed=-.95-.10*np.clip(G.y-4,0,99)+.12*nz.fbm(np.stack([G.x,G.y,0*G.x],-1),1.4,4,seed=4); f=gridfaces(G.nx//3+1,G.ny//3+1); X,Y,B=(a[::3,::3] for a in(G.x,G.y,bed)); obj('bed',np.stack([X,Y,B],-1).reshape(-1,3),gridfaces(*X.shape,flip=False),m)
    G.H=np.maximum(H,bed); near=distance_transform_edt(H<.0)*G.r; G.near=near.astype(np.float32); nn=nz.fbm(np.stack([G.x,G.y,0*G.x],-1),1.1,4,.55,seed=8); wash=1.05*np.exp(-near/.16)+.62*np.exp(-near/.42)*np.clip(.75+.55*nn,0,1.2)+.46*np.exp(-near/1.15)*np.clip(nn+.35,0,1.2); G.wash=gaussian_filter(wash,1).astype(np.float32)
    ground=lambda x,y:np.where((x>G.x0+.2)&(x<15.8)&(y<29.8)&(y>.1),G.at(bed,x,y),-9.-.0*x); foam=lambda x,y,t,z:G.at(G.wash,x,y,0.)*np.clip(.92+.55*np.clip(z*4,-1,1)+.16*np.sin(t*1.1+x*.9+y*.6),.35,1.4)
    return ground,foam,None
# ---------- beach
def shoreline(x): return 11.6+.62*np.sin(x*.21+.6)+.35*np.sin(x*.53+2.)+.12*np.sin(x*1.7)+.0035*x*x       # y of the still-water edge
def beach_ground(x,y):
    d=y-shoreline(x); z=np.where(d<0,.60*(1-np.exp(np.minimum(d,0)/7.2)),-d*.060-.0025*d*d); return np.where(y<60,np.maximum(z,-9),-9.)
WAVE=1.
def beach(q=1.,pumice=False):
    n,m=int(900*q),int(900*q); az=np.radians(np.linspace(-46,46,n)); r=np.geomspace(.6,30,m); A,R=np.meshgrid(az,r,indexing='ij'); X=R*np.sin(A); Y=R*np.cos(A); Z=beach_ground(X,Y); P=np.stack([X,Y,0*X],-1); d=Y-shoreline(X); dry=np.clip((-d-1.5)/2.,0,1)
    Z=Z+.013*nz.fbm(P,1.5,3,seed=3)*(.2+dry)+.0065*nz.fbm(P*np.array([1,1.6,1]),.24,4,.55,seed=4)*(.12+dry)-.010*np.clip(nz.ridge(P,.55,3,seed=6)-.55,0,1)*dry+.05*np.exp(-((d+2.6+.35*nz.noise(P,3.,5))/.45)**2)
    t=mat('sand'); g=t.n('NewGeometry',out=None); p=g.outputs['Position']; dd=t.attr('d'); n1=t.noise(p,1.3,6,.6); n2=t.noise(p,9.,8,.70); gr=t.noise(p,420.,2,.7); sp=t.n('TexVoronoi',{'Vector':p,'Scale':85.}); c=t.mix(t.map(t.add(t.mul(n1,.6),t.mul(n2,.4)),.35,.65),(.36,.30,.225),(.62,.545,.435)); c=t.mix(t.map(gr,.35,.65,.38,0),c,(.17,.135,.105)); sp3=t.n('TexVoronoi',{'Vector':p,'Scale':150.}); c=t.mix(t.mul(t.map(sp3,.12,.24,1,0),t.map(t.noise(p,2.1,4,.6),.45,.6)),c,(.62,.57,.50)); c=t.mix(t.map(sp,.10,.22,.6,0),c,(.09,.08,.075))
    wet=t.map(t.add(dd,t.mul(t.add(n1,-.5),1.5)),-2.7,-1.7); shine=t.map(t.add(dd,t.mul(t.add(n1,-.5),.7)),-1.5,-.4); c=t.mix(wet,c,t.mix(.55,c,(.03,.022,.016))); ro=t.add(t.map(wet,0,1,.92,.42),t.mul(shine,-.36))
    # dry sea-grass left by older tides, in two broken lines
    ln_=lambda c0,w0:t.m2('EXPONENT',t.mul(t.m2('POWER',t.m2('DIVIDE',t.add(t.add(dd,t.mul(t.add(n1,-.5),1.6)),c0),w0),2.),-1.)); gs=t.noise(t.n('VectorMath',{0:p,1:t.n('VectorMath',{0:t.noise(p,5.,3,out=1),'Scale':.35},operation='SCALE')},operation='ADD'),38.,5,.75); wr=t.mul(t.m2('MAXIMUM',ln_(2.9,.22),t.mul(ln_(5.4,.35),.8)),t.map(t.add(gs,t.mul(t.noise(p,1.9,4,.6),.7)),.80,.95)); c=t.mix(t.mul(wr,.9),c,(.035,.022,.013))
    b=None; t.end(t.n('BsdfPrincipled',{'Base Color':c,'Roughness':ro,'Normal':t.bump(t.add(t.add(t.mul(gr,.7),t.mul(n2,1.1)),t.mul(wr,1.6)),.016,t.map(shine,0,1,.9,.06)),'Coat Weight':t.mul(shine,.9),'Coat Roughness':.03,'Coat IOR':1.33}))
    obj('sand',np.stack([X,Y,Z],-1).reshape(-1,3),gridfaces(n,m,flip=True),t.m,attrs=dict(d=d.ravel()))
    # pebbles and shells, mostly along the old high-water line; a few boulders at the left
    r=np.random.default_rng(5); me=[]; mats=[]
    for k,col in enumerate(((.17,.165,.16),(.33,.31,.28),(.60,.57,.52),(.34,.24,.18),(.24,.245,.24),(.47,.42,.35))):
        s=mat(f'peb{k}'); q3=t; gp=s.n('NewGeometry',out='Position'); nn=s.noise(gp,30.,5,.6); s.end(s.n('BsdfPrincipled',{'Base Color':s.mix(s.map(nn,.35,.65),tuple(v*.7 for v in col),col),'Roughness':s.map(s.sep(gp)[2],.03,.10,.18,.62),'Normal':s.bump(nn,.003,.5)})); P_,_=rock(200+k,1.,40,.5,smooth=True); o=obj('p',P_.reshape(-1,3),gridfaces(40,80,wrap=True),s.m); me.append(o.data); bpy.data.objects.remove(o)
    from mathutils import Matrix,Euler
    for k in range(int(34000*q)):
        u=r.random(); y=5.2+6.5*r.random()**.8 if r.random()<.8 else 2.2+4*r.random(); x=r.uniform(-1,1)*(y*.62+1.2); y0=float(shoreline(np.array(x))); v=y0-y
        if u<.45: y=y0-abs(r.normal()*.55)-.05+.9*(r.random()<.35)*r.random(); x=r.uniform(-1,1)*8.4       # the washed band at the water
        elif u<.62: y=y0-2.6+r.normal()*.30; x=r.uniform(-1,1)*7.
        elif r.random()>np.clip(.55+.9*float(nz.noise(np.array([[x,y,0.]]),1.6,5)[0]),.05,1): continue
        s=.0165*np.exp(r.normal()*.60+(.38 if u<.62 else 0)); s=min(s,.095); z=float(beach_ground(np.array(x),np.array(y)))+s*.12+(.05*math.exp(-((y-y0+2.6)/.45)**2)); o=bpy.data.objects.new('peb',me[r.choice(6,p=(.17,.24,.17,.09,.15,.18))]); bpy.context.scene.collection.objects.link(o); o.matrix_world=Matrix.Translation((x,y,z))@Euler((r.normal()*.2,r.normal()*.2,r.random()*6.3)).to_matrix().to_4x4()@Matrix.Diagonal((s*1.3,s,s*.75,1))
    m_=limemat(.12)
    for x,y,z,s,sd in ((-7.4,13.6,-.15,1.15,31),(-5.6,14.4,-.35,.7,32),(-9.8,15.8,-.2,1.7,33),(-6.3,11.9,.0,.42,34),(-12.5,18.5,-.5,1.9,35),(-4.7,15.6,-.42,.45,36),(-8.2,11.4,.1,.55,37),(-5.2,8.2,.18,.30,34)): P_,_=rock(sd,s,int(260*q),.62); obj('rock',(P_+np.array([x,y,z],np.float32)).reshape(-1,3),gridfaces(P_.shape[0],P_.shape[1],wrap=True),m_)
    # small breakers: each comes in from 26 m out, steepens, curls over at knee depth, runs on as a foam front, washes up the beach and drains back
    Tw,Nw=5.6,4; lx=lambda x,k:.62*np.sin(x*(.31+.05*k)+k*2.1)+.22*np.sin(x*.9+k)+.10*np.sin(x*2.1+k*4)
    def rows(t): return [((t/(Nw*Tw)+k/Nw)%1.,k+Nw*int(np.floor(t/(Nw*Tw)+k/Nw))) for k in range(Nw)]
    out=lambda f:26.*(1-f)**1.35                       # metres from the still-water edge
    def parts(x,y,t):
        for f,k in rows(t):
            o=out(f); a=np.clip(.80+.42*np.sin(x*.27+k*1.7)+.18*np.sin(x*.71+k),.25,1.25); c=y-shoreline(x)-o-lx(x,k%7)*np.clip(o/3,.15,1); br=5.2+1.3*np.sin(x*.42+k*2.3); u=np.clip((br-o)/1.6,0,1); u=u*u*(3-2*u)          # u: 0 before it breaks, 1 when it has fallen
            gap=np.clip(.62+.75*np.sin(x*.23+k*2.4)+.35*np.sin(x*.57+k*1.1),0,1.15); H=.27*WAVE*a*gap*(.22+.42*np.exp(-((o-br)/3.6)**2))*np.clip(f*9,0,1)*np.clip(o/1.3,0,1)**.6*(1-.42*u); steep=np.exp(-((o-br-.35)/1.5)**2); yield f,k,o,a,c,H,u,steep
    def edge(x,t):
        w=(t/Tw+.10*np.sin(x*.5)+.05*np.sin(x*1.9+1))%1.; j=np.floor(t/Tw); A=.95+.35*np.sin(x*.37+j*1.9)+.22*np.sin(x*1.1+j)+.10*np.sin(x*3.3+j*2); q=np.where(w<.38,np.sin(w/.38*math.pi/2),np.cos((w-.38)/.62*math.pi/2)**1.0); return shoreline(x)-.20-.05*np.sin(x*2.9)-np.clip(A,.3,2)*np.maximum(q,0),w
    def surf(x,y,t):
        o_=np.zeros(x.shape+(3,),np.float32); near=(y<48)
        for f,k,o,a,c,H,u,st in parts(x,y,t):
            wf=(.75-.45*st)*(1-.3*u)+.10; h=near*H*np.exp(-(np.where(c<0,c/wf,c/(1.35+.5*(1-st))))**2); o_[...,2]+=h; o_[...,1]-=near*(h/np.maximum(H,1e-3))**3*H*1.05*st*np.where(c<.35,1,np.exp(-((c-.35)/.5)**2))
        P=np.stack([x,y,0*x],-1); o_[...,2]+=np.where(y<30,.026*np.clip(foam(x,y,t,None)*1.4-.2,0,1)*np.clip((y-shoreline(x)-.6)/1.6,.12,1)*nz.fbm(P,.42,3,.5,seed=12),0); d=y-shoreline(x); e,w=edge(x,t); film=beach_ground(x,y); o_[...,2]+=np.where(d<0,np.where(y>e,film+.020+.022*np.clip((y-e)/.7,0,1),film-.05),0); return o_
    def foam(x,y,t,z):
        P=np.stack([x,y,0*x],-1); N1=nz.fbm(P,1.1,4,.55,seed=8); fo=np.zeros_like(x); e,w=edge(x,t); q=y-e; fr=np.clip(1.15-.6*w,.45,1.1); fo=np.maximum(fo,fr*np.clip(1.1-q/.10,0,1.1)*(q>-.02)); fo=np.maximum(fo,fr*.90*np.exp(-np.clip(q,0,99)/1.5)*np.clip(.6+.65*N1,0,1.3)*(q>0))
        for f,k,o,a,c,H,u,st in parts(x,y,t):
            m=np.clip(a*1.15-.12,0,1.1)*np.clip(o/.8,0,1); fr=np.where(c<-.10,np.exp(-((c+.10)/(.14+.42*u))**2),np.exp(-(c+.10)/(.14+.85*u))); fo=np.maximum(fo,u*m*fr*np.clip(.95+.4*N1,0,1.3)); fo=np.maximum(fo,.55*st*m*np.exp(-((c+.02)/.07)**2)*np.clip(.6+.9*N1,0,1.2)); fo=np.maximum(fo,u*.52*m*np.exp(-np.clip(c,0,99)/2.3)*(c>0)*np.clip(.45+.75*N1,0,1.2))
        return np.where(y<42,np.clip(fo*1.25,0,.80),0)
    return beach_ground,foam,surf
# ---------- floating pumice for the ship view
RAFT_DY=0.
def raft(x,y):
    """how thickly the floating pumice lies, 0 to 1: long wind-drawn streaks, broken, with clear water between"""
    y=y+RAFT_DY; c_,s_=math.cos(.30),math.sin(.30); u=x*c_+y*s_; w=-x*s_+y*c_; P=np.stack([u*.085,w+.35*np.sin(u*.21),0*u],-1); a=nz.fbm(P,3.4,4,.58,seed=6); b=nz.noise(np.stack([u*.05,w*.45,0*u],-1),7.,4); c=nz.fbm(np.stack([u,w,0*u],-1),.9,3,.6,seed=2); return np.clip((a+.55*b+.22*c-.52)*1.15,0,1)
def pumice(S,t,num=5200,seed=9,q=1.,near=2.4):
    """pale floating stones, flat and half sunk, lying in the streaks and riding the moved water; the finest crumbs are in the water material (attribute raft)"""
    import ocean; r=np.random.default_rng(seed); s=mat('pumice'); g=s.n('TexCoord',out='Object'); nn=s.noise(g,2.6,6,.65); v=s.n('TexVoronoi',{'Vector':g,'Scale':6.}); v2=s.n('TexVoronoi',{'Vector':g,'Scale':15.}); oz=s.sep(g)[2]; wet=s.map(s.add(oz,s.mul(s.add(nn,-.5),.5)),-.12,.16,1,0); ob=s.n('ObjectInfo',out='Random'); c=s.mix(s.map(s.add(s.mul(nn,.6),s.mul(ob,.4)),.25,.75),(.27,.245,.22),(.56,.52,.475)); c=s.mix(s.mul(s.map(v,.10,.35,1,0),.6),c,(.12,.105,.095)); c=s.mix(s.mul(wet,.80),c,(.055,.050,.045))
    s.end(s.n('BsdfPrincipled',{'Base Color':c,'Roughness':s.map(wet,0,1,.95,.30),'Normal':s.bump(s.add(nn,s.add(s.mul(s.map(v,.05,.4),.8),s.mul(s.map(v2,.05,.4),.5))),.010,1.)})); me=[]
    for k in range(6): P,_=rock(300+k,1.,64,.62); P=np.stack([gaussian_filter(P[...,c],.8,mode=('nearest','wrap')) for c in range(3)],-1); o=obj('p',P.reshape(-1,3),gridfaces(64,128,wrap=True),s.m); me.append(o.data); bpy.data.objects.remove(o)
    n=num*22; a=np.radians(r.uniform(-52,52,n)); R=near*np.exp(r.random(n)**.85*(3.9+math.log(2.4/near))); x=R*np.sin(a); y=R*np.cos(a); den=raft(x,y); keep=r.random(n)<np.clip(den**1.3*.8,.002,1); x,y,R,den=(v_[keep][:num] for v_ in(x,y,R,den))
    H=[]
    d,_=ocean.at(t,x.astype(np.float32),y.astype(np.float32),chop=ocean.CHOP,which=(0,1,2)); sz=.0125*np.exp(r.normal(size=len(x))*.70)*np.clip(R/7,.75,5)**.75; from mathutils import Matrix,Euler
    for i in range(len(x)): o=bpy.data.objects.new('pum',me[i%6]); bpy.context.scene.collection.objects.link(o); k=min(float(sz[i]),.17,.018+.012*float(R[i])) if near<2 else min(float(sz[i]),.17); o.matrix_world=Matrix.Translation((x[i]+d[i,0],y[i]+d[i,1],d[i,2]+k*.02))@Euler((r.normal()*.16,r.normal()*.16,r.random()*6.3)).to_matrix().to_4x4()@Matrix.Diagonal((k*1.3,k,k*(.62 if near>=2 else .85),1)); H.append((o,x[i],y[i],k*.02,1/(1+k*9)))
    print('pumice',len(x)); X=np.array([h[1] for h in H],np.float32); Y=np.array([h[2] for h in H],np.float32)
    def move(t2):
        d2,_=ocean.at(t2,X,Y,chop=ocean.CHOP,which=(0,1,2)); dd=np.stack([(ocean.height_only(t2,X+e_,Y+f_,which=(0,1,2))-d2[:,2])/.15 for e_,f_ in((.15,0),(0,.15))],-1)
        for i,h in enumerate(H): m=h[0].matrix_basis; m.translation=(X[i]+d2[i,0],Y[i]+d2[i,1],d2[i,2]+h[3])
        return dd
    return move
