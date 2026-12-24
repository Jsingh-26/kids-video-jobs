"""Hills: "tmolus" (the mountain alone, with or without its cloud) and "hillside" (the river in an autumn valley)."""
from scenes import *
from erode import mountain
from scipy.ndimage import map_coordinates, gaussian_filter
def eroded(seed=1,H=1900.,W=13000.,D=11000.,x0=-6500.,y0=4000.):
    z,a=mountain(seed,H,W,D); g3=gaussian_filter(z,3.); z=g3+np.where(z>g3,45*np.tanh((z-g3)/45),z-g3); n,m=z.shape; q=lambda A,x,y:map_coordinates(A,[(np.asarray(x)-x0)/W*(n-1),(np.asarray(y)-y0)/D*(m-1)],order=1 if A is a else 3,mode='nearest'); return z,(lambda x,y:np.maximum(q(z,x,y),0)),(lambda x,y:q(a,x,y))
def clump(seed,mats,kind,k=5,S=9.):
    """a few whole trees as one light object, for forest seen from kilometres away"""
    r=np.random.default_rng(seed); B=Bag()
    for i in range(k):
        a,q=r.uniform(0,6.28),S*np.sqrt(r.random()); c=np.array([q*math.cos(a),q*math.sin(a),0]); h=r.uniform(6,12) if kind=='pine' else r.uniform(4,8); d,F=ico(2); u=(d[:,2]+1)/2; w=np.interp(u,[0,.12,.35,1],[.35,1,.8,.04])*h*.24 if kind=='pine' else np.sqrt(np.clip(1-d[:,2]**2,0,1))*h*.52; g=np.arctan2(d[:,1],d[:,0]); w=w*(1+.45*pn(np.cos(g)*1.7+i,np.sin(g)*1.7,u*4,seed)); B.add(np.stack([w*np.cos(g),w*np.sin(g),h*(.06+.94*u)*(1+.12*pn(d[:,0]*2,d[:,1]*2,i,seed))],-1)+c,F,lf=float(r.random()),dry=np.clip(1-u+.2,0,1))
    return B.obj(f'{kind}{seed}',mats)
def farleaf(name,a,b,c):
    t=mat(name); r=t.rnd(); lf=t.attr('lf'); n=t.noise(t.pos(),.9,3,.7); k=t.mix(lf,a,b); k=t.mix(t.map(r,.72,.95),k,c); k=t.mix(t.map(n,.4,.62,.0,.65),k,(.012,.013,.006)); return t.end(t.n('BsdfDiffuse',{0:k}))
def rockland(name='mount'):
    """mountain ground: rock where steep, scree and thin dry grass elsewhere, dark scrub; attributes steep, chan, forest"""
    t=mat(name); P=t.pos(); Z=t.sep(P)[2]; st=t.attr('steep'); ch=t.attr('chan'); fo=t.attr('forest'); a=t.noise(P,.0016,8,.62); b=t.noise(P,.011,8,.68); c=t.noise(P,.07,6,.7)
    X,Y,_=t.sep(P); bed=t.noise(t.xyz(t.mul(X,.0012),t.mul(Y,.0012),t.add(t.mul(t.add(Z,t.mul(X,.18)),.0085),t.mul(t.noise(P,.0021,4,.6),4.))),1.6,8,.62)
    soil=t.mix(t.map(a,.35,.65),(.235,.175,.095),(.335,.255,.135)); soil=t.mix(t.map(b,.45,.68,0,.7),soil,(.15,.125,.055)); soil=t.mix(t.map(c,.52,.68,0,.55),soil,(.075,.078,.032)); scree=t.mix(t.map(c,.35,.65),(.27,.245,.205),(.36,.33,.28)); rk=t.mix(t.map(bed,.34,.66),(.135,.118,.095),(.285,.25,.20)); rk=t.mix(t.map(c,.55,.70,0,.7),rk,(.09,.08,.065))
    k=t.add(st,t.add(t.mul(t.sub(b,.5),1.3),t.mul(t.sub(bed,.5),.35))); col=t.mix(t.map(k,.42,.66),soil,rk); col=t.mix(t.mul(t.map(ch,.5,1.),t.map(b,.4,.6,.2,.8)),col,scree); col=t.mix(t.mul(fo,.8),col,(.045,.046,.020)); h=t.add(t.add(t.mul(b,45.),t.mul(c,9.)),t.mul(t.mul(bed,t.map(st,.3,.7)),11.)); return t.end(t.n('BsdfPrincipled',{'Base Color':col,'Roughness':.95,'Specular IOR Level':.1,'Normal':t.n('Bump',{'Height':h,'Distance':1.,'Strength':.75})}))
def cloudbox(name,c,R,dens,seed,thr=.5,scale=1.,steps=1.,col=(1,1,1),under=0.):
    """a real cloud: density from noise inside an egg-shaped room, flat below, heaped above"""
    d,F=ico(4); R=np.array(R,float); o=obj(name,d*R*1.25,F,None); o.location=c; m=bpy.data.materials.new(name); m.use_nodes=True; T=m.node_tree; t=NT.__new__(NT); t.m=m; t.t=T; t.w=False; t.haze=False; T.nodes.clear(); out=T.nodes.new('ShaderNodeOutputMaterial')
    P=t.obj(); q=t.vm('DIVIDE',P,tuple(R)); X,Y,Z=t.sep(q); Zz=t.add(Z,t.mul(t.map(Z,0,-1,0,1,smooth=False),-.9)); rr=t.vm('LENGTH',t.xyz(X,Y,Zz),out=1); S=scale; w=t.vm('ADD',P,t.scale(t.vm('SUBTRACT',t.noise(P,.0021*S,2,out=1),(.5,.5,.5)),260./S)); w=t.vm('ADD',w,(seed*913.,seed*377.,0)); n=t.noise(w,.0026*S,8,.60); v=t.sub(1.,t.vor(w,.0052*S)); f=t.add(t.sub(1.,rr),t.add(t.mul(t.sub(n,.5),2.5),t.mul(t.sub(v,.55),.55))); D=t.mul(t.map(f,thr,thr+.30),dens); vol=t.n('VolumePrincipled',{'Color':col,'Density':D,'Anisotropy':.35,'Emission Strength':t.mul(D,1.),'Emission Color':(.36,.42,.52)}); T.links.new(vol,out.inputs['Volume']); o.data.materials.append(m); return o
def tmolus(O):
    """key cloud=on (sits on the summit) | lifted (risen clear and thinning) | none"""
    st=O.get('cloud','on'); r=np.random.default_rng(int(O.get('seed',5))); zg,h0,ar=eroded(1); z=zg; i,j=np.unravel_index(np.argmax(np.where(np.abs(np.arange(z.shape[0])/z.shape[0]-.5)[:,None]<.2,z,0)),z.shape); sx,sy=-6500+13000*i/(z.shape[0]-1),4000+11000*j/(z.shape[1]-1); H=float(z[i,j]); print('summit',sx,sy,H)
    C=(sx-250.,0.,235.); yaw=0.
    def hf(x,y):
        m=h0(x,y)*ss(y,4000,5600); f=ss(m,20,500); z=m+f*(26*fbm(x/420,y/420,0,5,.55,seed=62,ridge=True)+9*fbm(x/90,y/90,0,4,.6,seed=63)); near=ss(y,5200,3000); u=x-C[0]
        fh=95*np.clip(.25+fbm(x/1500,y/1100,0,5,.5,seed=64),0,2)*ss(y,900,2600)*ss(y,6200,4300)+14*fbm(x/240,y/240,0,4,seed=65)*ss(y,700,1800); kn=150*np.exp(-(((u+760)/520)**2+((y-1900)/330)**2))*(1+.25*fbm(x/300,y/300,0,4,seed=66)); return z+fh+kn
    el,az=27.,-68.; S=sky.world(el,az,strength=.115,sun=7.2,suncol=(1,.82,.60),aerosol=1.1,cloud=.55,cth=.60,cscale=.8,lit=(12,11,10),shade=(7,7.4,8.4),glow=.15,fill=1.,seed=3.6)
    haze(S,17500.,(.50,.60,.76),(.95,.88,.78),pw=2.5,h=900.,k=.74); HAZE['int']=True; cam(C,yaw,4.7,70,sy,8.)
    gg=np.hypot(*np.gradient(zg,13000/zg.shape[0])); slope=lambda x,y:map_coordinates(gg,[(x+6500)/13000*(zg.shape[0]-1),(y-4000)/11000*(zg.shape[1]-1)],order=1,mode='nearest')*(y>4500)
    fdens=lambda x,y,z,s:ss(.55*fbm(x/900,y/900,0,5,.6,seed=70)+.35*fbm(x/170,y/170,0,3,seed=71)+.75*ss(np.where(y>5200,ar(x,y),4.6),4.2,5.8)-.45*ss(s,.95,1.6)-1.0*ss(z,1150,1750)+.16,-.12,.28)
    chan=lambda x,y,z:ss(ar(x,y),5.1,6.2)*(y>5200)
    def steep(x,y,z): q=np.hypot(x-C[0],y); dr=np.gradient(q,axis=1); a=np.gradient(z,axis=1)/dr; b=np.gradient(z,axis=0)/(q*math.radians(33)/x.shape[0]); return ss(np.hypot(a,b),.62,1.65)
    fan(hf,rockland(),C,yaw,33,r0=500,R=16500,h=60.,na=1050,k=.0010,kmax=.0018,attrs=dict(steep=steep,chan=chan,forest=lambda x,y,z:fdens(x,y,z,slope(x,y))),name='mountain')
    pm=farleaf('pineleaf',(.030,.046,.017),(.048,.062,.022),(.085,.075,.026)); om=farleaf('oakfar',(.075,.070,.022),(.125,.095,.028),(.20,.115,.030)); Pi=[clump(900+i,pm,'pine') for i in range(5)]; Ok=[clump(910+i,om,'oak') for i in range(5)]
    n=int(float(O.get('trees',800000))); y=np.sqrt(r.uniform(1300**2,12500**2,n)); a=np.radians(r.uniform(-15.8,15.8,n)); x=C[0]+np.tan(a)*y; m=(y<6500)|(h0(x,y+60)>h0(x,y)-25); x,y=x[m],y[m]; s=slope(x,y); z=h0(x,y); q=fdens(x,y,z,s); m=r.random(len(x))<(q*.62+.035*(s<1.1)*ss(z,1500,900)); x,y=x[m],y[m]; z=hf(x,y); k=len(x); pine=r.random(k)<ss(z+220*pn(x/500,y/500,0,72),420,760); print('clumps',k)
    for nm,T,mm in(('pines',Pi,pine),('oaks',Ok,~pine)): P=np.stack([x,y,z-.8],-1)[mm]; scatter(nm,T,P,np.c_[np.zeros((len(P),2)),r.uniform(0,6.28,len(P))],r.uniform(.55,1.25,len(P))*np.where(P[:,1]<2600,.75,1.),rng=r)
    if st=='on': cloudbox('cap',(sx+60,sy-760,H-215),(1800,850,430),.013,1.,thr=.38,scale=.9); cloudbox('capw',(sx+1700,sy+200,H-60),(900,600,170),.006,4.,thr=.62,scale=1.2)
    elif st=='lifted': cloudbox('cap',(sx+380,sy,H+500),(1350,800,210),.0075,1.,thr=.52,scale=1.); cloudbox('capw',(sx-1500,sy+300,H+520),(700,500,110),.004,4.,thr=.72,scale=1.3)
    y=bpy.context.scene.cycles; y.volume_bounces=5; y.volume_step_rate=float(O.get('vstep',1.)); y.volume_max_steps=256
# ============================================================ hillside, second pass
class Valley2(Valley):
    """the river valley with worn hills, gravel bars on the inside of bends, cut banks on the outside, and the eroded mountain behind"""
    def __init__(s,*a,mt=None,mpos=(0,0),mh=1.,**k): super().__init__(*a,**k); s.mt,s.mpos,s.mh=mt,mpos,mh; s.lift=None; _,s.hz,s.ha=eroded(4,1900.,13000.,11000.)
    def bend(s,y): e=2.; return np.clip((s.xc(y+e)-2*s.xc(y)+s.xc(y-e))/e**2*60,-1,1)       # + : bends to the right, bar on the right
    def bar(s,x,y): d=s.d(x,y); b=s.bend(y); return np.clip(b*np.tanh(d/4.),0,1)
    def h(s,x,y):
        w=s.hw*(1+.25*np.sin(y/19)+.3*pn(y*.05,0,0,s.seed)); sd=s.d(x,y); d=np.abs(sd); br=s.bar(x,y); e=d-w-1.1*pn(x*.22,y*.22,0,s.seed+1)-.5*pn(x*.7,y*.7,0,s.seed+9)+3.4*br; g_=ss(br,.03,.30); ep=np.maximum(e,0); bank=g_*(.040*np.minimum(ep,9)+.70*ss(ep,6.5,11.))+(1-g_)*1.05*(1-np.exp(-ep/.8)); z=np.where(e>0,bank+.008*np.maximum(e,0),-1.0*(1-np.exp(np.minimum(e,0)/2.4)))
        z=z+ss(e,2,16)*(.55*fbm(x*.05,y*.05,0,5,seed=s.seed+2)+.12*fbm(x*.4,y*.4,0,3,seed=s.seed+12)); up=ss(d+38*fbm(x/150,y/150,0,3,seed=s.seed+3),s.floor,s.floor+520); hh=s.hz(x*3.6+1500,(y+300)*3.6+4600)/1900.; z=z+up*(s.side*(.35+1.35*gaus(hh))+4*fbm(x/60,y/60,0,4,seed=s.seed+5)+1.6*fbm(x/14,y/14,0,3,seed=s.seed+6)*ss(d,150,260))
        if s.mt is not None: z=z+s.mt(x-s.mpos[0],y-s.mpos[1])*s.mh
        if s.lift: z=z+s.lift(x,y)
        return z+s.wz(np.minimum(y,2500))
def gaus(h): return np.clip(h,0,1.2)**.85
def path_d(V,x,y):
    """distance to the two footpaths: one along the river, one down from our knoll"""
    p1=V.xc(y)-(V.hw+17+7*np.sin(y/33.)+5*np.sin(y/13.)); a=np.abs(x-p1); yy=np.clip(y,-60,120); p2=-62+18*np.sin((yy+40)/38.)+(yy+40)*.34; b=np.where((y>-60)&(y<112),np.abs(x-p2),99.); return np.minimum(a*2.2+.25,b)
def hillmat(V):
    """autumn valley ground: dry gold grass, grey-green herbs, bare soil, paths, river gravel; attributes bare gravel wet path far"""
    t=mat('valley2'); P=t.pos(); a=t.noise(P,.012,6,.6); b=t.noise(P,.09,8,.66); c=t.noise(P,.8,8,.68); d=t.noise(P,7.,6,.7); fa=t.map(t.n('CameraData',out=2),60,500,0,1); g=t.mix(t.map(t.add(t.mul(a,.55),t.mul(b,.45)),.40,.60),(.150,.130,.045),(.36,.265,.105)); g=t.mix(t.map(b,.52,.66,0,.65),g,(.125,.120,.050)); g=t.mix(t.map(c,.50,.68,0,.7),g,(.075,.070,.030)); g=t.mix(t.map(d,.5,.7,0,.5),g,(.42,.33,.17)); so=t.mix(t.map(c,.35,.65),(.215,.145,.085),(.36,.26,.16)); so=t.mix(t.map(d,.52,.7,0,.5),so,(.13,.09,.055)); k=t.add(t.attr('bare'),t.add(t.mul(t.sub(c,.5),1.1),t.mul(t.sub(b,.5),.7))); col=t.mix(t.map(k,.42,.60),g,so); col=t.mix(t.map(t.add(t.attr('path'),t.mul(t.sub(c,.5),.5)),.35,.7),col,t.mix(t.map(d,.4,.65),(.36,.275,.175),(.47,.38,.26)))
    v=t.vor(P,3.2); gr=t.mix(t.map(t.noise(P,1.7,6,.7),.35,.65),(.30,.265,.21),(.50,.46,.385)); gr=t.mix(t.map(v,.25,.6,0,.55),gr,(.17,.145,.11)); col=t.mix(t.map(t.add(t.attr('gravel'),t.mul(t.sub(c,.5),.8)),.35,.6),col,gr); st=t.attr('steep'); col=t.mix(t.map(t.add(st,t.mul(t.sub(b,.5),1.2)),.45,.75),col,t.mix(t.map(c,.35,.65),(.20,.17,.125),(.38,.33,.25))); mt=t.map(t.n('CameraData',out=2),2600,4200,0,1); m1=t.noise(P,.0018,8,.66); m2=t.noise(P,.012,6,.7); ml=t.mix(t.map(t.add(st,t.mul(t.sub(m2,.5),1.1)),.35,.75),(.25,.195,.105),(.30,.265,.21)); ml=t.mix(t.map(t.add(t.add(t.mul(m1,.6),t.mul(m2,.4)),t.mul(t.sep(P)[2],-.00009)),.40,.47),ml,(.045,.050,.022)); col=t.mix(mt,col,ml)
    w=t.attr('wet'); col=t.mix(w,col,t.mix(1.,col,(.42,.38,.33),'MULTIPLY')); h=t.add(t.add(t.mul(b,3.2),t.mul(c,.45)),t.add(t.mul(d,.05),t.mul(t.mul(m2,mt),45.))); return t.end(t.n('BsdfPrincipled',{'Base Color':col,'Roughness':t.map(w,0,1,.95,.4),'Specular IOR Level':.2,'Normal':t.n('Bump',{'Height':h,'Distance':1.,'Strength':t.mix(fa,(.45,)*3,(.8,)*3)})}))
def hillside(O):
    t=float(O.get('t',0)); r=np.random.default_rng(int(O.get('seed',5))); zg,h0,ar=eroded(1); x0,y0=-62.,-40.; V=Valley2(A=34,hw=6.5,floor=88,side=150,seed=50,mt=lambda x,y:h0(x,y)*ss(y,4000,5400),mpos=(3100.,-900.),mh=.92); lift=33.; V.lift=lambda x,y:lift*np.exp(-(((x-x0+16)/44)**2+((y-y0+8)/36)**2)**1.3)+.10*pn(x*.6,y*.6,0,70)*ss(np.hypot(x-x0,y-y0),60,10)-.10*ss(path_d(V,x,y),1.3,.3)
    g=float(V.h(np.array([x0]),np.array([y0]))[0]); C=(x0,y0,g+1.9); S=sky.world(21.,78.,strength=.115,sun=6.6,suncol=(1,.77,.50),aerosol=1.2,cloud=.7,cth=.57,cscale=1.,lit=(13,11.5,9.5),shade=(6.,6.2,6.9),glow=.3,fill=1.,seed=5.1); haze(S,9000.,(.56,.64,.78),(1.0,.88,.72),pw=2.5,h=700.,k=.85); HAZE['int']=True; yaw=14.; cam(C,yaw,-6.0,34,75.,8.)
    def steep(x,y,z): q=np.hypot(x-x0,y-y0); dr=np.gradient(q,axis=1); a=np.gradient(z,axis=1)/dr; b=np.gradient(z,axis=0)/(q*math.radians(66)/x.shape[0]); return ss(np.hypot(a,b),.42,1.3)*(y>150)
    e=lambda x,y:np.abs(V.d(x,y))-V.hw; gv=lambda x,y,z:ss(z-V.wz(np.minimum(y,2500)),.62,.30)*(e(x,y)<14)*(y<2600); fan(V.h,hillmat(V),C,yaw,66,r0=1.2,R=15500,h=20.,na=950,k=.0016,kmax=.0055,attrs=dict(steep=steep,gravel=gv,wet=lambda x,y,z:ss(z-V.wz(np.minimum(y,2500)),.16,.02)*(e(x,y)<14),path=lambda x,y,z:ss(path_d(V,x,y)+.35*pn(x*.5,y*.5,0,75),1.25,.35)*(y<900),bare=lambda x,y,z:.75*ss(fbm(x/14,y/14,0,5,.6,seed=61)+.35*fbm(x/70,y/70,0,3,seed=67),.05,.75)+.25*ss(e(x,y),9,2)),name='valley')
    n=2400; y=np.concatenate([np.linspace(-60,420,1500),np.linspace(421,2300,900)]); m=23; q=np.linspace(-1,1,m)*(V.hw*2.+5); gg=np.gradient(V.xc(y),y); nn=np.stack([1/np.sqrt(1+gg*gg),-gg/np.sqrt(1+gg*gg)],-1); X=V.xc(y)[:,None]+q*nn[:,:1]; Y=y[:,None]+q*nn[:,1:]; Z=V.wz(Y); obj('river',np.stack([X,Y,Z],-1).reshape(-1,3),gridfaces(n,m),watermat(t,rip=1.5,flow=(0,-1,0),deep=(.020,.036,.030),tint=(.62,.74,.62),clear=1.5,name='river',silt=.8),attrs=dict(depth=(Z-V.h(X,Y)).ravel(),calm=np.full(n*m,.15)))
    # plants: poplar and plane turning gold along the river, dark evergreen oak and juniper on the slopes, grey herbs and dry grass everywhere
    bk=bark(); F=flora(); gl=leafmat('goldleaf',(.20,.17,.030),(.34,.24,.040),(.40,.24,.05),(.34,.17,.045),dry=(.3,1.),tr=.5); g2=leafmat('greenleaf',(.075,.095,.026),(.13,.135,.035),(.30,.22,.05),(.34,.20,.05),dry=(.35,1.),tr=.45); hb=leafmat('herb',(.10,.105,.060),(.165,.155,.085),(.27,.20,.10),(.34,.25,.12),dry=(.2,.9),tr=.3); F['pla']=[tree(460+i,g2 if i%2 else gl,bk,H=8.+i,nleaf=15000,size=.20) for i in range(4)]; F['pop']=[juniper(480+i,gl if i else g2,bk,H=11+i,n=5200) for i in range(3)]; F['wil']=[shrub(490+i,gl if i%2 else g2,bk,R=1.5,n=6500,size=.09) for i in range(3)]; F['herb']=[shrub(495+i,hb,bk,R=.42,n=1500,size=.030) for i in range(4)]
    def put(k,x,y,s,j=.2,sink=.06): n=len(x); P=np.stack([x,y,V.h(x,y)-sink],-1); scatter(k+'v',F[k],P,yaws(r,n,.05),(r.uniform(*s,n))[:,None]*r.uniform(1-j,1+j,(n,3)),rng=r); print(k,n)
    n=5200; y=25+r.random(n)**1.6*1700; sd=r.choice([-1,1],n); x=V.xc(y)+sd*(V.hw+5+np.abs(r.normal(0,7,n))); cl=fbm(y/55,sd*3.,0,3,seed=71)+r.normal(0,.12,n); m=(cl>.18)&(V.bar(x,y)<.35)&(path_d(V,x,y)>2.5)&~((sd<0)&(y<260)&(r.random(n)<.72)); x,y=x[m],y[m]; k=r.random(len(x)); put('pla',x[k<.30],y[k<.30],(.5,1.1)); q=(k>.30)&(k<.52); put('pop',x[q],y[q],(.6,1.15),.12); put('wil',x[k>.52],y[k>.52],(.5,1.3))
    for k,n,s,sd in(('oak',2300,(.5,1.25),72),('jun',2200,(.5,1.4),73),('shr',5200,(.4,1.9),74)):
        y=y0+25+r.random(n*4)**1.6*2600; a=np.radians(yaw+r.uniform(-33,33,n*4)); x=x0+np.tan(a)*(y-y0); q=1.3*fbm(x/110,y/110,0,4,.6,seed=sd)+.75*ss(np.abs(V.d(x,y)),70,230)+r.normal(0,.22,n*4); q[(e(x,y)<9)|(path_d(V,x,y)<2.)]=-9; q[np.hypot(x-x0,y-y0)<(75 if k!='shr' else 14)]=-9; o=np.argsort(-q)[:n]; put(k,x[o],y[o],s)
    def fanpts(n,R0,R1,p=2.): d=(r.uniform(R0**p,R1**p,n))**(1/p); a=np.radians(yaw+r.uniform(-32,32,n)); return x0+d*np.sin(a),y0+d*np.cos(a)
    x,y=fanpts(30000,4,330,1.5); m=(fbm(x/11,y/11,0,4,.6,seed=76)+r.normal(0,.22,len(x))>.12)&(e(x,y)>6)&(path_d(V,x,y)>1.1); put('herb',x[m],y[m],(.45,1.7))
    gm=grassmat('grassh',dry=(-.25,.55),g=((.11,.12,.035),(.18,.165,.05)),d=((.40,.29,.13),(.54,.41,.21))); T=grassset(t,[dict(seed=500+i,mat=gm,n=70,h=[.28,.42,.60][i%3],w=.0034,spread=.10,ears=.35*(i%2),wind=.4,az=.4) for i in range(9)])
    for nm,n,R0,R1,s,p in(('g0',15000,1.6,20,(.45,1.1),2.),('g1',42000,16,120,(.9,2.1),1.7),('g2',46000,100,420,(1.8,3.6),1.6)):
        x,y=fanpts(n,R0,R1,p); q=fbm(x/8,y/8,0,5,.62,seed=77)+.6*pn(x/45,y/45,0,78)+r.normal(0,.20,n); m=(q>-.12)&(e(x,y)>4.5)&(path_d(V,x,y)>1.); x,y=x[m],y[m]; P=np.stack([x,y,V.h(x,y)-.02],-1); scatter(nm,T,P,yaws(r,len(P)),r.uniform(*s,len(P))[:,None]*[1.,1.,.75],rng=r)
    R=reedset(t,.6,5,2,lod=.12,seed0=20); n=30000; y=-20+r.random(n)**1.4*900; sd=r.choice([-1,1],n); x=V.xc(y)+sd*(V.hw+r.uniform(-1.6,2.8,n)); m=(pn(y*.05,sd*5.,0,79)+.4*pn(y*.21,sd*2.,0,80)+r.normal(0,.1,n)>.05)&(V.bar(x,y)<.25); x,y=x[m],y[m]; z=V.h(x,y); m=(z-V.wz(y)>-.5)&(z-V.wz(y)<.75); plantreeds('bedh',R,np.stack([x,y,z-.03],-1)[m],r,t,.6,.3,scale=(.75,1.15)); print('reeds',m.sum())
    lm=limestone('limeh',moss=.05,S=.8)
    for i,(d,a,s) in enumerate([(7.5,-19,.42),(8.6,-15.,.22),(6.4,-22,.24),(14,20,.55),(15.5,23,.8)]): X=x0+d*math.sin(math.radians(yaw+a)); Y=y0+d*math.cos(math.radians(yaw+a)); rock(520+i,lm,6 if i<3 else 5,(1.1,.85,.6),link=True,loc=(X,Y,float(V.h(np.array([X]),np.array([Y]))[0])+s*.08),size=s,yaw=i*2.1)
    lf=limestone('limehf',S=.3,base=((.20,.18,.14),(.42,.38,.30))); B=[rock(540+i,lf,4,(1.,.8,.6)) for i in range(5)]; n=9000; x,y=fanpts(n,30,1200,1.4); cl=fbm(x/28,y/28,0,5,.6,seed=63); gb=(e(x,y)<9)&(e(x,y)>-1.)&(V.bar(x,y)>.2); m=((cl>.62)&(e(x,y)>8)&(path_d(V,x,y)>1.4))|gb; x,y=x[m],y[m]; s=np.where(gb[m],.10+.25*r.random(m.sum())**3,.15+1.1*r.random(m.sum())**4); P=np.stack([x,y,V.h(x,y)-s*.12],-1); k=len(P); scatter('bh',B,P,np.stack([r.normal(0,.2,k),r.normal(0,.2,k),r.uniform(0,6.28,k)],-1),s,rng=r)
