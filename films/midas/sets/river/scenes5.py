"""Third pass: "meadow" (low in grass and wild flowers in the wind, the river beyond) and the plants of "sprouts"."""
from scenes import *
def bent(H,bend,n=12,r=None):
    """a stalk that leans down the wind (+x)"""
    s=np.linspace(0,1,n); th=bend*(.25+.75*s**1.3)+(r.normal(0,.05) if r is not None else 0); T=np.stack([np.sin(th),0*s+(r.normal(0,.08) if r is not None else 0),np.cos(th)],-1); T=nrm(T); C=np.cumsum(T,0)*H/n; return C-C[0],T
def flower(seed,kind,M,wind=1.,t=0.):
    r=np.random.default_rng(seed); H=dict(poppy=.52,daisy=.46,yellow=.40,blue=.50)[kind]*r.uniform(.8,1.15); C,T=bent(H,(.42+.10*math.sin(t*2.3+seed))*wind+r.uniform(.0,.12),14,r); B=Bag(); v,f=tube(C,np.linspace(.0016,.0010,14),5); B.add(v,f,dry=.2,u=.6,lf=.4)
    for k in range(5):                                                       # a few narrow leaves low on the stalk
        i=1+k*2; a=r.uniform(0,6.28); u=np.linspace(0,1,7); D=nrm(np.array([math.cos(a)+.7*wind,math.sin(a),.9])[None]*(1-u[:,None]*.4)+np.array([.5*wind,0,-.7])*u[:,None]); P=C[i]+np.cumsum(D,0)*r.uniform(.05,.10)/7; v,f=ribbon(P,nrm(np.cross(D,[0.01,.02,1.])),.0035*np.sin(np.pi*np.clip(u*.9+.1,0,1))+.0003,.3); B.add(v,f,dry=.3,u=np.repeat(u,3),lf=r.random())
    st=B.obj(f'st{kind}{seed}',M['stem']); up=nrm(T[-1]*.8+np.array([.35*wind,r.normal(0,.2),.35])); a_=nrm(np.cross(up,[.1,1.,.05])); b_=np.cross(up,a_); c=C[-1]; B=Bag()
    np_,L,W,cup=dict(poppy=(5,.027,.021,.75),daisy=(17,.013,.0026,.12),yellow=(8,.0095,.0042,.35),blue=(12,.013,.0032,.55))[kind]
    for k in range(np_):
        a=k*2*math.pi/np_+r.normal(0,.10); o=a_*math.cos(a)+b_*math.sin(a); u=np.linspace(0,1,7); D=nrm(o[None]*(1-cup*.55*u[:,None]**2)+up[None]*(cup*(1.15-.5*u[:,None]))+r.normal(0,.10,3)); P=c+np.cumsum(D,0)*L*r.uniform(.85,1.1)/7; w=W*np.sin(np.pi*np.clip(.12+.80*u,0,1))**.7; v,f=ribbon(P,nrm(np.cross(D,up)),w,.12); B.add(v,f,dry=.2,u=np.repeat(u,3)*.6+.4,lf=r.random())
    he=B.obj(f'he{kind}{seed}',M[kind]); d,F=ico(1); e=obj(f'ey{kind}{seed}',c+up*(.003 if kind!='poppy' else .006)+d*dict(poppy=.0042,daisy=.0046,yellow=.003,blue=.003)[kind]*[1,1,.8],F,M['eye' if kind in('daisy','yellow') else 'dark'],link=False); return st,he,e
def meadow(O):
    t=float(O.get('t',0)); wind=float(O.get('wind',1)); r=np.random.default_rng(int(O.get('seed',21))); V=Valley(A=20,hw=6.5,floor=90,side=70,far=(3300,8800,1350),seed=50); y0=-6.; yaw=27.; x0=float(V.xc(np.array([y0]))[0])-25; base=V.h
    V.h=lambda x,y:base(x,y)+5.6*np.exp(-(((x-x0+4)/19)**2+((y-y0+3)/19)**2)**1.4)+.07*pn(x*.5,y*.5,0,70)*ss(np.hypot(x-x0,y-y0),90,10); g=float(V.h(np.array([x0]),np.array([y0]))[0]); C=(x0,y0,g+.62)
    S=sky.world(31.,-58.,strength=.125,sun=7.2,suncol=(1,.84,.62),aerosol=1.1,cloud=.8,cth=.52,cscale=.9,lit=(13,12.2,11.),shade=(6.4,6.8,7.6),glow=.25,fill=1.1,seed=7.7); haze(S,5200.,(.60,.70,.84),(1.,.92,.80),pw=2.5,h=1500.,k=.95); cam(C,yaw,-2.4,35,1.75,5.6)
    valley_ground(V,C,yaw,74,h=9.,t=t,r0=.4,R=15000,k=.0016,na=900,grass=((.105,.160,.032),(.25,.235,.080)))
    F=flora(); pl=leafmat('planeleaf',(.075,.135,.025),(.13,.20,.045),(.24,.25,.07),(.30,.27,.08),dry=(.5,1.1),tr=.45); F['pla']=[tree(460+i,pl,bpy.data.materials['bark'],H=9.+i,nleaf=17000,size=.21) for i in range(4)]
    def put(k,P,s): n=len(P); scatter(k+'m',F[k],P,yaws(r,n,.05),(r.uniform(*s,n))[:,None]*r.uniform(.8,1.2,(n,3)),rng=r)
    n=900; y=24+r.random(n)**1.7*1500; q=r.choice([-1,1],n)*(V.hw+3+np.abs(r.normal(0,8,n))); x=V.xc(y)+q; m=(pn(x*.02,y*.02,0,71)+r.normal(0,.2,n)>.02)&(np.abs(V.d(x,y))>V.hw+2.5)&((q>0)|(y>150)); P=np.stack([x,y,V.h(x,y)-.1],-1)[m]; put('pla',P,(.55,1.2))
    for k,n,s,sd in(('oak',900,(.6,1.3),72),('jun',900,(.6,1.4),73),('shr',2600,(.5,2.),74)):
        y=y0+45+r.random(n*3)**1.7*2300; a=np.radians(yaw+r.uniform(-38,38,n*3)); x=x0+np.tan(a)*(y-y0); e=np.abs(V.d(x,y)); q=fbm(x/95,y/95,0,3,seed=sd)+.5*ss(e,60,200)+r.normal(0,.25,n*3); q[e<V.hw+7]=-9; o=np.argsort(-q)[:n]; put(k,np.stack([x[o],y[o],V.h(x[o],y[o])-.08],-1),s)
    R=reedset(t,wind,6,3,lod=.6,seed0=20); n=9000; y=5+r.random(n)**1.5*160; sd=r.choice([-1,1],n); x=V.xc(y)+sd*(V.hw+r.uniform(-1.2,2.6,n)); z=V.h(x,y); m=(z>-.5)&(z<.7)&(pn(x*.11+sd*7,y*.11,0,85)+r.normal(0,.12,n)>.10); plantreeds('bedm',R,np.stack([x,y,z-.03],-1)[m],r,t,wind,.35)
    # grass: every tuft bends the same way, down the wind
    gm=grassmat('grassm',dry=(.20,.95),g=((.085,.150,.024),(.150,.225,.042)),d=((.40,.33,.15),(.56,.46,.24))); sp=[dict(seed=700+i,mat=gm,n=[46,60,40,70][i%4],h=[.34,.46,.58,.26][i%4],w=.0026,spread=.10,ears=[.0,.45,.6,.0][i%4],wind=1.05*wind,lean=.45,az=0.,seg=9) for i in range(10)]; T=grassset(t,sp); wz=.32
    ya=lambda n:tilt_rot(wz+r.normal(0,.30,n),np.clip(.10*wind+r.normal(0,.05,n),0,.4),np.full(n,wz))
    for nm,n,R0,R1,s in(('m0',5200,.62,5.5,(.62,1.05)),('m1',17000,5,26,(.8,1.35)),('m2',15000,24,90,(1.2,2.6))):
        d=np.sqrt(r.uniform(R0**2,R1**2,n)); a=np.radians(yaw+r.uniform(-36,36,n)); x,y=x0+d*np.sin(a),y0+d*np.cos(a); m=(pn(x*.45,y*.45,0,75)+r.normal(0,.3,n)>-.42)&(np.abs(V.d(x,y))>V.hw+1.5); m&=(d>1.5)|(np.abs(np.degrees(a)-yaw)>9+8*(d<1.0)); P=np.stack([x,y,V.h(x,y)-.01],-1)[m]; k=len(P); scatter(nm,T,P,ya(k),r.uniform(*s,k)*(1 if nm!='m0' else 1),rng=r)
    M=dict(stem=leafmat('fstem',(.07,.12,.025),(.12,.18,.04),(.2,.2,.07),(.25,.2,.1),dry=(.4,1.2),tr=.25),poppy=leafmat('poppy',(.56,.030,.012),(.70,.060,.018),(.5,.04,.02),(.6,.06,.02),dry=(.9,2.),tr=.55,gloss=.03,tg=(1.4,.8,.6)),daisy=leafmat('daisy',(.78,.77,.72),(.84,.83,.78),(.7,.66,.55),(.7,.66,.55),dry=(.9,2.),tr=.4,tg=(1,1,1)),yellow=leafmat('yell',(.80,.52,.03),(.85,.62,.05),(.7,.4,.03),(.7,.4,.03),dry=(.9,2.),tr=.45,tg=(1.2,1.,.5)),blue=leafmat('blue',(.10,.10,.52),(.20,.14,.60),(.2,.12,.5),(.2,.12,.5),dry=(.9,2.),tr=.45,tg=(1.1,1.,1.3)))
    for nm,c in(('eye',(.72,.42,.03)),('dark',(.018,.014,.016))): q=mat('f'+nm); M[nm]=q.end(q.n('BsdfPrincipled',{'Base Color':c,'Roughness':.8}))
    for kind,n,sd,th in(('poppy',900,81,.12),('daisy',2600,82,.0),('yellow',2400,83,.02),('blue',900,84,.12)):
        S_=[flower(i,kind,M,wind,t) for i in range(5)]; d=np.sqrt(r.uniform(.85**2,20**2,n)); q=r.random(n)<.22; d[q]=r.uniform(.9,4.2,q.sum()); a=np.radians(yaw+r.uniform(-33,33,n)); x,y=x0+d*np.sin(a),y0+d*np.cos(a); m=pn(x*.55,y*.55,0,sd)+r.normal(0,.16,n)>th; m&=(d>1.25)|(np.abs(np.degrees(a)-yaw)>12); P=np.stack([x,y,V.h(x,y)-.01],-1)[m]; k=len(P); rot=ya(k); pk=r.integers(0,5,k); sc_=r.uniform(.80,1.25,k); print(kind,k)
        for j in range(3): scatter(kind+str(j),[s[j] for s in S_],P,rot,sc_,pick=pk)
def shoot(seed,mat,H=.12):
    """a reed shoot: a stiff green spear of rolled sheaths, the taller ones with their first blades"""
    r=np.random.default_rng(seed); B=Bag(); n=16; s=np.linspace(0,1,n); a=r.uniform(0,6.28); b=r.uniform(.02,.16); C=np.stack([np.cos(a)*b*H*s**1.8,np.sin(a)*b*H*s**1.8,H*s-.01],-1); w=.0030+.012*H; v,f=tube(C,w*np.clip(1.04-s**1.7,0.02,1)**.8*(1+.10*(np.floor(s*4)%2)),8); B.add(v,f,dry=np.repeat(np.clip(.55-s*1.6,.0,.5),8),u=np.repeat(.35+s*.6,8),lf=r.random())
    for k in range(int(np.clip((H-.07)/.035,0,6))):
        q=.35+.12*k; p=C[min(n-1,int(q*n))]; m=11; u=np.linspace(0,1,m); az=a+k*math.pi+r.normal(0,.4); o=np.array([math.cos(az),math.sin(az),0]); L=H*r.uniform(.45,.75); D=nrm(o[None]*(.28+.75*u[:,None])+np.array([0,0,1.])*(1.25-1.35*u[:,None]**1.5)); P=p+np.cumsum(D,0)*L/m; P[0]=p; v,f=ribbon(P,nrm(np.cross(D,[.02,.01,1.])),(.0028+.022*H)*np.minimum(1,.5+u*4)*np.clip(1-u**2.2,0,1)**.8+.0002,.4); B.add(v,f,dry=.05,u=np.repeat(.3+u*.6,3),lf=r.random())
    return B.obj(f'shoot{seed}',mat)
def sprouts(r,stage,ground,t,wind,wa):
    """what grows on the filled hole: stage=shoots (a few weeks) or young (early summer)"""
    gm=leafmat('shootleaf',(.085,.170,.022),(.150,.250,.040),(.26,.12,.07),(.34,.20,.10),dry=(.25,.95),tr=.42,gloss=.06)
    def spots(n,rx,ry,dmin):
        P=[]
        for _ in range(n*30):
            a=r.uniform(0,6.28); q=np.sqrt(r.random()); p=np.array([HOLE[0]+rx*q*math.cos(a)+r.normal(0,.03),HOLE[1]+ry*q*math.sin(a)])
            if all(np.hypot(*(p-c))>dmin for c in P): P.append(p)
            if len(P)>=n: break
        return np.array(P)
    if stage=='shoots':
        S_=[shoot(950+i,gm,[.055,.075,.10,.13,.16,.20][i%6]) for i in range(18)]; P=spots(74,.52,.40,.032); k=len(P); scatter('shoots',S_,np.c_[P,ground(P[:,0],P[:,1])-.004],tilt_rot(r.uniform(0,6.28,k),np.abs(r.normal(0,.10,k)),r.uniform(0,6.28,k)),r.uniform(.75,1.25,k),rng=r); return
    m=bpy.data.materials.get('reed') or reedmat(); Y=[reed(970+i,m,t,phase=i*.8,wind=wind*.75,plume=False,H=[1.15,1.35,1.6,1.8,1.25,1.5][i%6],lod=.7) for i in range(9)]
    for o in Y:                                                               # this year's growth: green to the ground
        a=o.data.attributes['dry'].data; v=np.empty(len(a),np.float32); a.foreach_get('value',v); a.foreach_set('value',v*.10)
    P=spots(92,.60,.44,.040); k=len(P); q=.52*(1-.40*np.hypot((P[:,0]-HOLE[0])/.62,(P[:,1]-HOLE[1])/.44)); scatter('youngreeds',Y,np.c_[P,ground(P[:,0],P[:,1])-.01],tilt_rot(wa+r.normal(0,.5,k),np.abs(r.normal(.04,.04,k)),np.full(k,wa)),q*r.uniform(.85,1.1,k),rng=r)
    S_=[shoot(950+i,gm,[.07,.10,.14,.18][i%4]) for i in range(8)]; P=spots(34,.80,.56,.05); k=len(P); scatter('shoots',S_,np.c_[P,ground(P[:,0],P[:,1])-.004],yaws(r,k),r.uniform(.8,1.3,k),rng=r)
