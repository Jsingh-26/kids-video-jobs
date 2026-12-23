"""Two places for the cart: the dim stone hall and the steppe track."""
from util import *
from mats import pbsdf
import mats
def slabs(X,Y,w,h,rng_seed,gap=.007,rag=.02,stagger=True):
    """irregular courses of stone -> height 0..1 (0 in the joint), id per stone, distance to the joint (m)"""
    X=X+rag*pn(np.stack([X*1.7,Y*1.7,X*0],-1),rng_seed); Y=Y+rag*pn(np.stack([X*1.9,Y*1.9,X*0+5],-1),rng_seed)
    r=np.random.default_rng(rng_seed); rows=np.cumsum(r.uniform(.72,1.30,400)*h); rows-=rows[200]; i=np.searchsorted(rows,Y); y0,y1=rows[i-1],rows[np.minimum(i,399)]; best=None
    W=r.uniform(.65,1.45,(400,400))*w; E=np.cumsum(W,1); E-=E[:,200:201]; E+=r.uniform(-w,w,(400,1)); j=np.empty(len(X),int); x0=np.empty(len(X)); x1=np.empty(len(X))
    for k in np.unique(i): m=i==k; q=np.searchsorted(E[k],X[m]); j[m]=q; x0[m]=E[k][q-1]; x1[m]=E[k][np.minimum(q,399)]
    d=np.minimum(np.minimum(X-x0,x1-X),np.minimum(Y-y0,y1-Y)); cid=(i*733+j*97)%997/997.; tilt=np.stack([((i*31+j*17)%101/101.-.5),((i*13+j*71)%103/103.-.5)],-1); return d-gap,cid,tilt,(X-(x0+x1)/2,Y-(y0+y1)/2)
def stone(name,a,b,dirt,rough=.72,scale=1.,wear=.0):
    """attributes: cid, joint (m to the joint)"""
    N=mat(name); geo=N.n('NewGeometry',out=None); P=geo.outputs['Position']; cid=N.attr('cid'); jt=N.attr('joint'); S=N.n('VectorMath',{0:P,1:N.xyz(N.mul(cid,53.),N.mul(cid,31.),0)},operation='ADD')
    n1=N.noise(S,2.6*scale,6,.6,.6); n2=N.noise(S,19*scale,6,.62); n3=N.noise(P,120*scale,4,.6); n4=N.noise(P,430*scale,3,.55); vo=N.n('TexVoronoi',{'Vector':S,'Scale':46*scale}); pit=N.mul(N.map(vo,.05,.24,1,0),N.map(n2,.52,.62))
    c=N.mix(N.map(n1,.3,.72),a,b); c=N.mix(N.map(N.add(N.mul(cid,1.),N.mul(n1,.2)),.15,1.1,0,.6),c,tuple(np.array(a)*np.array([1.25,1.1,.92]))); c=N.mix(N.map(n2,.5,.72,0,.5),c,tuple(np.array(b)*1.35)); c=N.mix(N.map(n2,.28,.44,.55,0),c,tuple(np.array(a)*.45)); c=N.mix(N.map(n3,.55,.75,0,.4),c,tuple(np.array(a)*.5)); c=N.mix(N.mul(pit,.7),c,tuple(np.array(a)*.3))
    dq=N.map(N.add(jt,N.mul(N.m2('SUBTRACT',n2,.5),.05)),-.004,.045,.95,0); dq=N.m2('MAXIMUM',dq,N.map(N.noise(P,.9,6,.62,.5),.50,.70,0,.75)); c=N.mix(dq,c,N.mix(n3,tuple(np.array(dirt)*.7),tuple(np.array(dirt)*1.25)))
    vein=N.map(N.m2('ABSOLUTE',N.m2('SUBTRACT',N.noise(S,1.3*scale,5,.6,1.4),.5)),.0,.012,.5,0); c=N.mix(N.mul(vein,N.map(cid,.4,.6)),c,tuple(np.array(a)*.35))
    if wear: z=N.sep(P); sk=N.noise(N.xyz(N.mul(z[0],3.4),N.mul(z[1],3.4),N.mul(z[2],.42)),1,6,.66); c=N.mix(N.map(sk,.50,.74,0,.62),c,tuple(np.array(a)*.34)); pa=N.noise(P,.75,5,.64); c=N.mix(N.map(pa,.50,.62,0,.55),c,(.40,.325,.24)); so=N.mul(N.map(N.add(z[2],N.mul(N.noise(P,.9,5,.6),2.2)),2.7,5.0),.85); c=N.mix(so,c,(.035,.028,.023)); c=N.mix(N.map(z[2],.42,.0,0,.55),c,tuple(np.array(a)*.42))
    h=N.add(N.add(N.mul(n2,1.2),N.mul(n3,.42)),N.add(N.mul(n4,.16),N.mul(pit,-.9))); nor=N.bump(h,.0038,.9); r=N.map(N.add(N.mul(n2,.5),N.mul(dq,.6)),.2,.9,rough-.22,min(.97,rough+.22)); return N.endc(pbsdf(N,c,r,nor,.42),tuple((np.array(a)+np.array(b))/2*.95))
def grid(x,y): X,Y=np.meshgrid(x,y,indexing='ij'); return X.ravel(),Y.ravel(),gridfaces(len(x),len(y))
def quad(name,p,m):
    return obj(name,np.array(p,float),np.array([[0,1,2,3]]),m,smooth=False)
from finish import DOOR; DX,DW,DH,WYH=DOOR['DX'],DOOR['DW'],DOOR['DH'],DOOR['WYH']     # doorway: centre x, width, height, wall y
def hall(M,cam):
    fl=stone('floor',(.235,.195,.155),(.36,.31,.25),(.30,.235,.165),.80); wl=stone('wall',(.20,.150,.110),(.33,.26,.195),(.25,.185,.125),.85,.8,1.)
    f_=.012 if cam=='cart' else .032; fx=np.r_[np.arange(-6.5,-1.6,.03),np.arange(-1.6,4.4,f_),np.arange(4.4,7.5,.035)]; fy=np.r_[np.arange(-7,-3.2,.035),np.arange(-3.2,2.4,f_),np.arange(2.4,4.95,max(f_,.022))]; X,Y,F=grid(fx,fy); d,cid,t,c=slabs(X,Y,.92,.62,4,.006,.05); e=ss(d,-.004,.016+.018*cid); w=fbm(np.stack([X*1.1,Y*1.1,X*0],-1),4,.55,2); H=e*.017+.010*(cid-.5)+t[:,0]*c[0]*.016+t[:,1]*c[1]*.016+.007*w+.0025*fbm(np.stack([X*16,Y*16,X*0],-1),3,.6,3)*e; H-=.012*ss(fbm(np.stack([X*2.3,Y*2.3,X*0+4],-1),4,.6,8),.28,.45)*e*(d<.10)
    H-=.014; obj('floor',np.stack([X,Y,H],-1),F,fl,attrs={'cid':cid,'joint':d})
    def wall(name,o,ux,U,Z,mask=None,seed=9):
        u,z,F=grid(U,Z); d,cid,t,c=slabs(u,z-.3,.88,.44,seed,.004,.055); e=ss(d,-.004,.03); H=e*.030+.022*(cid-.5)+.013*fbm(np.stack([u*5,z*5,u*0],-1),4,.6,seed)*e+t[:,0]*c[0]*.05; cx_=np.abs(c[0]); H-=.030*ss(fbm(np.stack([u*3.1,z*3.1,u*0+2],-1),4,.62,seed+7),.16,.42)*ss(.13-d,0,.11)      # chipped corners and edges
        pl=ss(z+.18*fbm(np.stack([u*1.4,z*1.4,u*0],-1),5,.6,seed+2),2.25,2.42); H=H*(1-pl)+pl*(.052+.012*fbm(np.stack([u*.9,z*.9,u*0],-1),4,.55,seed+4)); nrm=np.cross(ux,[0,0,1.]); V=np.array(o)[None]+u[:,None]*np.array(ux)+z[:,None]*np.array([0,0,1.])-nrm*H[:,None]*(1 if name!='wl' else -1)
        if mask is not None: q=F; ok=~mask(u[q],z[q]).any(1); F=F[ok]
        return obj(name,V,F,wl if True else None,attrs={'cid':cid,'joint':np.where(pl>.5,1.,d),'pl':pl})
    ds=.022 if cam=='cart' else .04; dl,dr=DX-DW/2,DX+DW/2; mk=lambda u,z:(u>dl-.02)&(u<dr+.02)&(z<DH+.02); wall('wb',(0,WYH,0),(1,0,0),np.arange(-6.5,7.5,ds),np.arange(-.05,6.2,ds),mk,9); wall('wl',(-6.2,0,0),(0,1,0),np.arange(-7,4.7,.03),np.arange(-.05,6.2,.03),None,12); 
    # mud plaster above the stone: same material family, so tint through a second material on a thin shell is avoided; the attribute 'pl' drives it
    N=wl.node_tree; b=[n for n in N.nodes if n.type=='BSDF_PRINCIPLED'][0]; old=b.inputs['Base Color'].links[0].from_socket; A=NT.__new__(NT); A.m=wl; A.t=N; A.out=None; geo=A.n('NewGeometry',out=0); n1=A.noise(geo,1.1,6,.62,.4); n2=A.noise(geo,30,5,.6); pc=A.mix(A.map(n1,.32,.7),(.27,.150,.085),(.46,.31,.20)); pc=A.mix(A.map(n2,.5,.75,0,.4),pc,(.52,.38,.26)); A.set(b.inputs['Base Color'],A.mix(A.attr('pl'),old,pc))
    from cart import piece,line
    # doorway: thick timber jambs, lintel, stone sill
    for sx in(-1,1): xj=DX+sx*(DW/2+.02); piece('jamb',line((xj,WYH+.12,0),(xj-sx*.05,WYH+.12,DH+.05),160),(1,0,0),.105,.24,M['beam'],9,90,.002,.008,9,bev=.010,chk_w=.004)
    piece('lintel',line((DX-DW/2-.55,WYH+.10,DH+.16),(DX+DW/2+.55,WYH+.10,DH+.17),170),(0,1,0),.27,.155,M['beam'],8,90,.002,.010,9,bev=.012,chk_w=.004); piece('sill',(lambda q:q-np.stack([0*q[:,0],0*q[:,0],.050*np.exp(-((q[:,0]-DX-.05)/.42)**2)+.006*np.sin(q[:,0]*9)],1))(line((DX-DW/2-.05,WYH+.12,.012),(DX+DW/2+.05,WYH+.12,.02),90)),(0,1,0),.30,.045,fl,8,60,.003,.008,0,bev=.012)
    for cx,cy in((-3.95,.4),(-3.95,-3.2),(5.6,2.6),(1.05,3.35)):
        zz=np.linspace(.0,6,240); rr=np.interp(zz,[0,6],[.205,.165]); piece('col',np.c_[np.full(240,cx)+.02*np.sin(zz),np.full(240,cy),zz],(1,0,0),rr,rr,M['beam'],2.0,150,.002,.008,16,bev=.01,chk_w=.0045); piece('base',line((cx,cy,-.02),(cx,cy,.17),40),(1,0,0),.33,.33,fl,2.4,90,.003,.012,0,bev=.03)
    for k in range(9): piece('beam',line((-6.4+k*1.6,-7,5.55),(-6.4+k*1.6+.03,4.7,5.6),90),(1,0,0),.13,.15,M['beam'],5,40,.002,.012,3)
    dk=mat('dark'); dk.end(dk.n('BsdfDiffuse',{'Color':(.10,.065,.04)})); dk=dk.m; quad('roof',[(-6.6,-7.2,5.8),(7.6,-7.2,5.8),(7.6,4.9,5.8),(-6.6,4.9,5.8)],dk); quad('wr',[(7.4,-7.2,-.1),(7.4,4.9,-.1),(7.4,4.9,6),(7.4,-7.2,6)],dk); quad('wf',[(-6.6,-6.9,-.1),(7.6,-6.9,-.1),(7.6,-6.9,6),(-6.6,-6.9,6)],dk)
    # outside the door: bright court, a low wall, sky
    s=mat('out'); geo=s.sep(s.n('NewGeometry',out=0)); n=s.noise(s.xyz(geo[0],0,geo[2]),1.3,5,.6); z=s.add(geo[2],s.mul(n,.5)); tr=s.noise(s.xyz(geo[0],0,geo[2]),2.6,6,.65); c=s.mix(s.map(z,.75,.9),(.60,.42,.25),(.40,.275,.165)); c=s.mix(s.map(z,1.95,2.05),c,(.50,.42,.33)); tz=s.add(geo[2],s.mul(tr,2.2)); c=s.mix(s.m2('MULTIPLY',s.map(z,1.9,2.05),s.map(tz,3.75,3.45)),c,(.13,.135,.075)); c=s.mix(s.map(tz,3.55,3.85),c,(.66,.80,1.)); c=s.mix(.80,c,(1.,.965,.90)); lp=s.n('LightPath',out=0); quad('court',[(-9,WYH+6,-2),(9,WYH+6,-2),(9,WYH+6,9),(-9,WYH+6,9)],s.end(s.n('Emission',{'Color':c,'Strength':s.map(lp,0,1,5.,9.,False)}))).visible_shadow=False
    g=mat('outg'); quad('outground',[(-9,WYH+.35,-.05),(9,WYH+.35,-.05),(9,WYH+6,-.05),(-9,WYH+6,-.05)],g.end(g.n('BsdfDiffuse',{'Color':(.5,.38,.25)})))
    # little things on the floor: straw, grit
    r=np.random.default_rng(3); k=2600; p=np.stack([r.uniform(-2.5,4.2,k),r.uniform(-3,2.3,k),np.full(k,.008)],-1); a=r.uniform(0,6.28,k); L=r.uniform(.015,.09,k); d=np.stack([np.cos(a),np.sin(a),r.normal(size=k)*.05],-1); t=np.linspace(0,1,5); S=p[:,None]+d[:,None]*(L[:,None]*t[None])[...,None]; S[...,2]+=.01*np.sin(t*3.14)[None]*r.random((k,1)); m=mat('straw'); rn=m.attr('rnd'); sm=m.end(pbsdf(m,m.mix(rn,(.26,.175,.080),(.58,.44,.235)),.6)); hair('straw',S,.0011,sm,r.random(k)); dress(M,sm,cam=='cart')
    k=5000; pebbles('grit',np.stack([r.uniform(-2.8,4.4,k),r.uniform(-3.1,2.4,k),np.full(k,.003)],-1),r.uniform(.002,.009,k)*r.random(k)**.6+.0012,fl,r)
def lathe(name,prof,at,m,n=90,seed=1,lean=(0,0),wob=.006):
    prof=np.array(prof,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(prof,axis=0),axis=1))]; t=np.linspace(0,L[-1],110); from scipy.ndimage import gaussian_filter1d as gf; r=gf(np.interp(t,L,prof[:,0]),1.3,mode='nearest'); z=gf(np.interp(t,L,prof[:,1]),1.0,mode='nearest'); a=np.linspace(0,2*np.pi,n,endpoint=False); R,A=np.meshgrid(r,a,indexing='ij'); Z=np.repeat(z[:,None],n,1); V=np.stack([R*np.cos(A),R*np.sin(A),Z],-1).reshape(-1,3); s=V[:,2].max()
    for k in range(2): V[:,k]+=wob*fbm(V*(3/s)+k*7,3,.5,seed)*3*s*np.minimum(1,R.ravel()/.03)
    V[:,0]+=lean[0]*V[:,2]; V[:,1]+=lean[1]*V[:,2]; return obj(name,V+np.array(at),gridfaces(110,n,wrap=True,flip=False),m)
def jar(name,h,at,m,seed=1,neck=.42,lugs=2,lean=(0,0)):
    b=np.array([(.001,0),(.17,0),(.19,.02),(.30,.22),(.375,.46),(.36,.66),(.25,.84),(neck*.42,.90),(neck*.42,.945),(neck*.56,.985),(neck*.57,1.0),(neck*.50,1.0),(neck*.36,.95),(neck*.36,.88),(.24,.80),(.30,.6),(.001,.5)])*h; lathe(name,b,at,m,120,seed,lean)
    for k in range(lugs):
        a=seed*1.3+k*np.pi; t=np.linspace(0,1,22); rr=(.255+.12*np.sin(np.pi*t)*1.0-.03*t)*h; from util import tube
        P=np.stack([np.cos(a)*rr+at[0],np.sin(a)*rr+at[1],(.70+.17*t)*h+at[2]],-1); v,f=tube(P,np.full(22,.020*h),10)[:2]; obj(name+'h%d'%k,v,f,m)
def heap(name,at,R,H,r,m,n=11000,L=(.10,.34)):
    a=np.linspace(0,2*np.pi,90,endpoint=False); q=np.linspace(0,1,40); Q,A=np.meshgrid(q,a,indexing='ij'); f=lambda x,y:H*np.clip(1-((x/R)**2+(y/(R*.72))**2),0,1)**.75*(1+.35*fbm(np.stack([x*3,y*3,0*x],-1),3,.5,17)); x=(Q*R*np.cos(A)).ravel(); y=(Q*R*.72*np.sin(A)).ravel(); obj(name+'core',np.stack([x,y,f(x,y)-.02],-1)+at,gridfaces(40,90,wrap=True),m)
    u=np.sqrt(r.random(n))*1.12; a=r.uniform(0,6.283,n); x=u*R*np.cos(a); y=u*R*.72*np.sin(a); p=np.stack([x,y,f(x,y)+.004+.03*r.random(n)**3],-1)+at; b=r.uniform(0,6.283,n); l=r.uniform(*L,n); d=np.stack([np.cos(b),np.sin(b),r.normal(size=n)*.28],-1); t=np.linspace(-.5,.5,5); S=p[:,None]+d[:,None]*(l[:,None]*t[None])[...,None]; S[...,2]=np.maximum(S[...,2]-.10*l[:,None]*(2*t[None])**2,.004+at[2]); hair(name,S,.0015,m,r.random(n))
def dress(M,straw,far):
    """the hall as a place people use: a straw heap, store jars, a bench of offerings, a hanging cloth, a sheaf and small pots on the cart"""
    from cart import piece,line; r=np.random.default_rng(31); A=mats.clay('clayA',(.33,.165,.085),(.47,.27,.155)); B=mats.clay('clayB',(.235,.155,.100),(.36,.255,.17),.6); D=mats.clay('clayD',(.095,.075,.062),(.155,.125,.10),.5)
    heap('strawheap',np.array([-3.35,1.95,0.]),1.10,.66,r,straw,16000 if far else 7000)
    for k,(h,x,y,m,nk) in enumerate([(1.12,2.05,3.95,A,.46),(.92,2.72,4.10,B,.50),(.66,2.42,3.42,D,.44),(.50,3.02,3.58,A,.40),(1.02,-4.75,3.55,B,.46),(.70,-4.55,2.85,A,.44),(.44,-1.05,4.18,D,.42)]): jar('jar%d'%k,h,(x,y,-.004),m,k+2,nk,2,(r.normal()*.012,r.normal()*.012))
    # bench with offerings along the wall
    for yy in(4.02,4.24): piece('bench',line((-.95,yy,.47),(.75,yy+.01,.475),120),(0,1,0),.105,.024,M['old'],7,60,.0015,.004,6,bev=.005)
    for xx in(-.78,.55): piece('benchleg',line((xx,4.13,0),(xx,4.13,.45),30),(1,0,0),.045,.17,M['old'],6,40,.0015,.004,3,bev=.006)
    bowl=np.array([(.001,0),(.045,0),(.05,.008),(.115,.062),(.128,.085),(.121,.086),(.10,.058),(.001,.02)])
    for k,(x,y,s,m) in enumerate([(-.76,4.10,1.1,A),(-.45,4.18,.9,D),(.18,4.08,1.25,B),(.52,4.2,.9,A)]): lathe('bowl%d'%k,bowl*s,(x,y,.495),m,80,k+20)
    jar('jug1',.34,(-.16,4.2,.495),D,14,.5,1); jar('jug2',.24,(.38,4.0,.495),A,15,.5,1)
    # a madder cloth hung from a peg rail
    u=np.linspace(0,1,150); v=np.linspace(0,1,120); U,Vv=np.meshgrid(u,v,indexing='ij'); fo=.030*np.sin(U*38+2.2*np.sin(U*7)+.6*Vv)*(.45+.8*Vv)+.018*np.sin(U*13+1); X=-.98+1.45*U+.02*np.sin(Vv*5+U*9); Z=2.62-1.45*Vv-.06*np.abs(np.sin(U*np.pi*4))**.6*(1-Vv)-.02*np.sin(U*17); N=mat('madder'); P=N.n('NewGeometry',out=0); z=N.sep(P); w=N.m2('SINE',N.mul(z[2],900)); b=N.m2('MULTIPLY',N.map(N.m2('ABSOLUTE',N.m2('SUBTRACT',N.m2('PINGPONG',z[2],.06),.03)),.010,.013,1,0),N.map(z[2],1.52,1.50)); c=N.mix(N.map(N.noise(P,5,5,.6),.3,.7),(.155,.036,.022),(.27,.075,.042)); c=N.mix(N.mul(b,.8),c,(.36,.26,.14)); c=N.mix(N.map(N.noise(P,2.2,5,.6),.5,.75,0,.5),c,(.22,.13,.085)); obj('cloth',np.stack([X,4.46+fo,Z],-1).reshape(-1,3),gridfaces(150,120),N.end(pbsdf(N,c,.9,N.bump(N.add(N.mul(w,.12),N.noise(P,220,3)),.0012,.7),.15)))
    piece('rail_',line((-1.12,4.45,2.60),(.62,4.45,2.61),60),(0,1,0),.022,.022,M['old'],3,24,.001,.003,2,bev=.004)
    # on the cart: a tied sheaf, two small pots, a folded sack
    n=1500; a=r.uniform(0,6.283,n); q=np.sqrt(r.random(n)); t=np.linspace(0,1,8); L=r.uniform(.62,.86,n); w=.055+.075*np.abs(t-.42)**1.3*2.2; S=np.stack([-.62+L[:,None]*t[None]*.97,.10+(q*np.cos(a))[:,None]*w[None]*1.25+.24*t[None],.735+.05+(q*np.sin(a))[:,None]*w[None]*.85+.02*r.random((n,1))],-1); hair('sheaf',S,.0017,straw,r.random(n)); e=S[:,-1]; k=700; i=r.integers(0,n,k); g=e[i]+r.normal(size=(k,3))*.006; hair('ears',np.stack([g,g+[.022,.006,-.002],g+[.05,.014,-.010]],1),.0045,straw,r.random(k))
    jar('pot1',.30,(.45,-.17,.722),A,7,.48,2); jar('pot2',.22,(.62,.16,.722),D,8,.5,1)
    # straw and dirt swept against the walls and trodden by the cart
    k=5200 if far else 2500; x=r.uniform(-4.5,5.5,k); y=np.where(r.random(k)<.45,4.45-np.abs(r.normal(size=k))*.5,r.normal(size=k)*1.2+.4); b=r.uniform(0,6.283,k); l=r.uniform(.03,.20,k); d=np.stack([np.cos(b),np.sin(b),0*b],-1); t=np.linspace(0,1,4); S=np.stack([x,y,np.full(k,.010)],-1)[:,None]+d[:,None]*(l[:,None]*t[None])[...,None]; S[...,2]+=.012*np.sin(t*3.14)[None]*r.random((k,1)); hair('straw2',S,.0014,straw,r.random(k))
def pebbles(name,p,s,m,r,rough=0):
    """many small faceted stones in one mesh"""
    import itertools
    t=(1+5**.5)/2; v=np.array([(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)],float); v/=np.linalg.norm(v[0]); f=np.array([(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)])
    ed={}; V=list(v); G=[]
    def mid(a,b):
        q=(min(a,b),max(a,b))
        if q not in ed: x=(V[a]+V[b])/2; V.append(x/np.linalg.norm(x)); ed[q]=len(V)-1
        return ed[q]
    for a,b,c in f: ab,bc,ca=mid(a,b),mid(b,c),mid(c,a); G+=[(a,ab,ca),(b,bc,ab),(c,ca,bc),(ab,bc,ca)]
    if rough: V0,G0=V,G; G=[]; ed={}; [G.extend([(a,mid(a,b),mid(c,a)),(b,mid(b,c),mid(a,b)),(c,mid(c,a),mid(b,c)),(mid(a,b),mid(b,c),mid(c,a))]) for a,b,c in G0]
    V=np.array(V); G=np.array(G); k=len(p); n=len(V); Q=np.repeat(V[None],k,0)*(1+.55*pn(np.repeat(V[None],k,0).reshape(-1,3)*1.1+np.repeat(np.arange(k),n)[:,None]*3.71).reshape(k,n))[...,None]; ax=r.uniform(0,6.28,k)
    if rough:                                                            # broken stone: knock flat faces off at random
        for _ in range(6): dn=r.normal(size=(k,1,3)); dn/=np.linalg.norm(dn,axis=2)[:,:,None]; h_=r.uniform(.45,.85,(k,1)); o_=np.maximum((Q*dn).sum(2)-h_,0); Q=Q-dn*o_[...,None]*.93
    Q=Q*np.stack([np.ones(k),r.uniform(.6,1,k),r.uniform(.45,.8,k)],-1)[:,None]; c,s_=np.cos(ax)[:,None],np.sin(ax)[:,None]; Q=np.stack([Q[...,0]*c-Q[...,1]*s_,Q[...,0]*s_+Q[...,1]*c,Q[...,2]],-1)*np.asarray(s)[:,None,None]+p[:,None]
    return obj(name,Q.reshape(-1,3),(G[None]+np.arange(k)[:,None,None]*n).reshape(-1,3),m,attrs={'cid':np.repeat(r.random(k),n),'joint':np.full(k*n,1.)},smooth=not rough)
HAZE=(.93,.62,.36)
def haze(N,sh,dist=900.,mx=.93):
    d=N.n('CameraData',out=2); f=N.mul(N.m2('SUBTRACT',1,N.m2('EXPONENT',N.mul(d,-1./dist))),mx); f=N.mul(f,N.n('LightPath',out=0)); return N.n('MixShader',{0:f,1:sh,2:N.n('Emission',{'Color':HAZE,'Strength':.62})})
def track(x): return .55*np.sin(x*.045+.0)*ss(x,3,40)*6-1.6*ss(x,10,60)*1.0
RUTX=0.                                                                    # camera ruts: worn wheel ruts ahead of the cart as well
def ground(X,Y):
    yc=track(X); u=Y-yc; near=np.stack([X,Y,X*0],-1); rut=np.exp(-((np.abs(u)-WYR-.02*pn(near*1.3,3))/.105)**2); dep=.050*(1+.5*pn(near*.7,5))
    h=-rut*dep+.022*np.exp(-((np.abs(u)-WYR)/.24)**2)+.020*fbm(near*1.8,4,.5,2)+.030*np.exp(-(u/.33)**2)+.10*ss(np.abs(u),1.15,2.6)+.10*fbm(near*.35,3,.5,8)*ss(np.abs(u),1,4)
    au=np.abs(u); wn=pn(near*3.1,12); bh=ss(-X,-.10,.10); nr=1-ss(np.hypot(X,Y),7,16); w_=.040+.007*pn(near*9,13); g_=1/(1+((au-WYR-.010*wn)/w_)**6); h=h-nr*g_*bh*(.040+.014*pn(near*2.3,14)+.007*pn(near*13,15))+nr*bh*(.026+.016*pn(near*5,16))*np.exp(-((np.abs(au-WYR)-.085)/.032)**2)      # fresh wheel tracks behind the cart, soil squeezed up beside them
    ct=np.exp(-(np.abs(X)/.27)**3); h=h+ct*(.030+.014*pn(near*8,17))*np.exp(-((np.abs(au-WYR)-.082)/.034)**2)+.030*np.exp(-((X-.30)/.09)**2)*np.exp(-((au-WYR)/.06)**2)                                                         # and a little bow wave where each wheel stands
    f=ss(np.hypot(X,Y),14,120)
    if RUTX:
        g2=1/(1+(np.abs(au-WYR-.030*pn(near*.8,21)-.012*pn(near*4,22))/(.074+.014*pn(near*1.7,23)+.010*pn(near*6,28)))**5); h=h+RUTX*.022*fbm(near*5,5,.62,29)*np.exp(-((au-WYR)/.32)**2)-RUTX*g2*(.095+.030*pn(near*1.1,24)+.012*pn(near*9,25))+RUTX*(.030+.020*pn(near*3,26)+.010*pn(near*12,27))*np.exp(-((np.abs(au-WYR)-.120)/.040)**2); rut=np.maximum(rut,g2)
    return h+.064+f*2.2*fbm(near*.018,3,.5,21)*(1-.7*np.exp(-(u/9)**2)),rut,u
WYR=.68
def steppe(M,cam='road'):
    r=np.random.default_rng(8); N=mat('soil'); geo=N.n('NewGeometry',out=None); P=geo.outputs['Position']; rut=N.attr('rut'); vg=N.attr('verge'); a=N.noise(P,1.4,6,.62); b=N.noise(P,14,6,.65); c3=N.noise(P,75,5,.65); c4=N.noise(P,320,3,.6)
    c=N.mix(N.map(a,.3,.7),(.265,.165,.095),(.41,.285,.180)); c=N.mix(N.map(b,.45,.75,0,.6),c,(.52,.385,.255)); c=N.mix(N.map(b,.25,.42,.5,0),c,(.150,.088,.050)); c=N.mix(N.mul(rut,.55),c,(.50,.365,.24)); c=N.mix(N.map(c3,.55,.72,0,.5),c,(.17,.11,.07)); c=N.mix(N.mul(vg,N.map(N.add(a,N.mul(b,.5)),.55,.95,.2,.9)),c,(.35,.245,.105))
    far=N.map(N.n('CameraData',out=2),25,140); c=N.mix(far,c,N.mix(N.map(N.noise(P,.045,6,.6,.6),.38,.62),(.34,.215,.085),(.47,.345,.15))); h=N.add(N.add(N.mul(b,1.6),N.mul(c3,.6)),N.mul(c4,.2)); soil=N.endc(haze(N,pbsdf(N,c,.93,N.bump(h,.012,.9),.2)),(.34,.23,.135))
    xs=np.r_[np.arange(-3.6,5,.019),5+np.cumsum(.019*1.0145**np.arange(420))]; xs=xs[xs<330]; ysp=np.r_[np.arange(0,1.7,.017),1.7+np.cumsum(.017*1.018**np.arange(360))]; ysp=ysp[ysp<330]; ys=np.r_[-ysp[:0:-1],ysp]
    X,Y,F=grid(xs,ys); H,ru,u=ground(X,Y); near=np.stack([X,Y,X*0],-1); nf=1-ss(np.hypot(X,Y),6,14); H=H+nf*(.006*fbm(near*11,4,.6,31)+.0022*fbm(near*48,2,.6,33)*(1-ru*.5)); H=H+nf*ru*.004*np.sin(X*52+3*pn(near*3))*.5; obj('soil',np.stack([X,Y,H],-1),F,soil,attrs={'rut':ru,'verge':ss(np.abs(u),1.0,1.9)})
    HF=1.9 if RUTX else 1.
    # land to the horizon: plain, long hills, one smooth burial-like mound far off
    ang=np.linspace(-1.9,1.9,520); rad=np.geomspace(230,9000,130); A,R=np.meshgrid(ang,rad,indexing='ij'); X2,Y2=(R*np.cos(A)).ravel(),(R*np.sin(A)).ravel(); q=np.stack([X2,Y2,X2*0],-1); R=R.ravel(); H2=-1+3*fbm(q*.004,3,.5,3)+ss(R,1500,5200)*(210*np.maximum(0,.35+fbm(q*.00042,5,.5,44)))*ss(R,1500,7000)+34*np.exp(-(((X2-1250)**2+(Y2+330)**2)**.5/95)**2)
    N=mat('land'); P=N.n('NewGeometry',out=0); n=N.noise(P,.012,7,.62,.5); c=N.mix(N.map(n,.36,.64),(.25,.155,.065),(.46,.33,.15)); obj('land',np.stack([X2,Y2,(H2+1)*HF-1],-1),gridfaces(520,130),N.end(haze(N,pbsdf(N,c,.95,N.bump(n,9,.6),.1),2300 if not RUTX else 4200)))
    # stones
    k=5200; x=np.r_[r.uniform(-3.5,7,3600),r.uniform(5,30,1600)]; y=track(x)+np.where(r.random(k)<.68,np.sign(r.normal(size=k))*(1.22+r.normal(size=k)*.26),r.uniform(-7,7,k)); cl=fbm(np.stack([x*.9,y*.9,x*0],-1),3,.5,91)>-.05+.35*r.normal(size=k); x,y=x[cl],y[cl]; k=len(x); z,ru,_=ground(x,y); s=(.003+.034*r.random(k)**7)*np.where(ru>.5,.5,1)*np.where(x>5,1.6,1); m=stone('pebble',(.20,.145,.105),(.36,.28,.205),(.36,.24,.145),.85,3.); pebbles('stones',np.stack([x,y,z+s*.10],-1),s*1.15,m,r,rough=1); k=16000; x=r.uniform(-3.2,3.5,k); y=r.uniform(-2.5,3,k); z,_,_=ground(x,y); s=r.uniform(.0012,.0045,k); pebbles('gravel',np.stack([x,y,z+s*.4],-1),s,m,r)
    # dry feather grass: a few tufts, instanced with random turn, size and lean
    N=mat('grass'); t=N.attr('h'); rn=N.n('ObjectInfo',out=5); b=N.attr('rnd'); c=N.mix(t,N.mix(rn,(.21,.155,.070),(.17,.150,.065)),N.mix(b,(.50,.355,.170),(.68,.54,.33))); g=N.end(haze(N,N.n('MixShader',{0:.45,1:pbsdf(N,c,.6,None,.3),2:N.n('BsdfTranslucent',{'Color':c})})))
    tm=[]
    for q in range(9):
        nb=[70,95,120,60,80,150,45,100,75][q]; sp=[.05,.08,.10,.04,.07,.12,.05,.06,.09][q]; hh=[.22,.30,.38,.16,.26,.33,.45,.20,.36][q]; a=r.uniform(0,6.28,nb); rr=sp*np.sqrt(r.random(nb)); L=hh*r.uniform(.45,1.1,nb); ln=r.uniform(.05,.75,nb); T=np.linspace(0,1,7); ax=a+r.normal(size=nb)*.7; w=r.uniform(.0011,.0028,nb)*(1.0 if q%2 else .8)
        cx=(rr*np.cos(a))[:,None]+np.cos(ax)[:,None]*(L*ln)[:,None]*T**1.9; cy=(rr*np.sin(a))[:,None]+np.sin(ax)[:,None]*(L*ln)[:,None]*T**1.9; cz=L[:,None]*(T-.28*ln[:,None]*T**2.4); C=np.stack([cx,cy,cz],-1); sd=np.stack([-np.sin(ax),np.cos(ax),0*ax],-1)[:,None]*(w[:,None]*(1-T**2.2*.92))[...,None]; V=np.stack([C-sd,C+sd],2).reshape(-1,3); f=gridfaces(7,2); F=(f[None]+np.arange(nb)[:,None,None]*14).reshape(-1,4); o=obj('tuft',V,F,g,attrs={'h':np.tile(np.repeat(T,2),nb),'rnd':np.repeat(r.random(nb),14)}); tm.append(o.data); bpy.data.objects.remove(o)
    k=15000; x=np.r_[r.uniform(-3.5,12,5500),12+110*r.random(9500)**1.5]; y=track(x)+np.r_[r.uniform(-9,9,5500),r.uniform(-1,1,9500)*(12+x[5500:]*.55)]; z,ru,u=ground(x,y); q=np.stack([x,y,x*0],-1); dens=ss(np.abs(u)+.55*fbm(q*.8,3,.5,71),1.0,1.75)*ss(fbm(q*.42,3,.5,77),-.38,.18)+.10*np.exp(-(u/.28)**2); dens=dens*np.where(np.hypot(x+1.95,y-2.12)<1.25,.12,1)*np.where((x<.6)&(y<2.0)&(y>.6),.35,1); q_=np.clip(((x+3.02)*3.12+(y-2.42)*(-1.87))/(3.12**2+1.87**2),0,1); dl_=np.hypot(x+3.02-3.12*q_,y-2.42+1.87*q_); dens=dens*np.where((cam=='wheel')&(dl_<.62),0,1); keep=r.random(k)<dens; col=bpy.data.collections.new('grass'); bpy.context.scene.collection.children.link(col)
    for i in np.where(keep)[0]:
        o=bpy.data.objects.new('t',tm[r.integers(9)]); s=r.uniform(.55,1.25)*(1.25 if x[i]>12 else 1)*(.45 if abs(u[i])<.6 else 1); o.location=(x[i],y[i],z[i]-.006); o.scale=(s,s,s*r.uniform(.8,1.2)); o.rotation_euler=(r.normal()*.10+.06,r.normal()*.10+.10,r.uniform(0,6.28)); col.objects.link(o)
    return int(keep.sum())
