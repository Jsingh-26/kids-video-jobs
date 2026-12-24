"""A Minoan ship under sail, for the middle distance (60 m and more): 24 x 3.6 m crescent hull, one wide low linen sail with a yard above and a boom below, steering oar, light stern cabin, a few small figures. Numbers from sets/reference.md section 5. Sits on the moved water and rocks with it."""
import numpy as np, math, bpy
from mathutils import Matrix, Euler, Vector
from util import *; import nz
L=12.; B=1.8      # half length, half beam
def sheer(t): return .80+.18*t*t+2.75*np.abs(t)**4.6+np.where(t>0,.75*np.abs(t)**7,0)
def keel(t): return -.72+.10*t*t+(sheer(t)+.60)*np.abs(t)**5.
def beam(t): return B*np.clip(1-np.abs(t)**2.7,0,1)**.62+.05
def hull(n=150,m=34):
    t=np.sin(np.linspace(-1,1,n)*math.pi/2); u=np.linspace(-1,1,m); T,U=np.meshgrid(t,u,indexing='ij'); a=np.abs(U); b=beam(T); s=sheer(T); k=keel(T); y=np.sign(U)*b*np.sin(a*math.pi/2)**.78*(1-.10*a**6); z=k+(s-k)*(1-np.cos(a*math.pi/2))**1.02; return np.stack([T*L,y,z],-1),T,U
def mats():
    M={}; t=mat('hull'); o=t.n('TexCoord',out='Object'); x,y,z=t.sep(o); h=t.attr('band'); n1=t.noise(o,1.6,8,.65); n2=t.noise(t.n('VectorMath',{0:o,1:(.6,1,9.)},operation='MULTIPLY'),1.,7,.6); st=t.noise(t.n('VectorMath',{0:o,1:(6,6,.5)},operation='MULTIPLY'),1.,6,.6)
    c=t.mix(t.map(n2,.35,.65),(.36,.27,.18),(.60,.49,.35)); c=t.mix(t.mul(t.mul(t.map(h,.52,.54),t.map(h,.80,.82,1,0)),t.map(n1,.30,.42,.4,1)),c,(.70,.63,.50)); c=t.mix(t.mul(t.mul(t.map(h,.80,.815),t.map(h,.87,.885,1,0)),.85),c,(.42,.20,.07)); c=t.mix(t.mul(t.mul(t.map(h,.90,.91),t.map(h,.955,.965,1,0)),.8),c,(.05,.11,.19))
    c=t.mix(t.map(h,.50,.40,0,.88),c,(.035,.026,.020)); c=t.mix(t.mul(t.map(st,.52,.72),.55),c,(.16,.12,.085)); wet=t.map(t.add(z,t.mul(t.add(n1,-.5),.5)),.05,.35,1,0); pl=t.m2('ABSOLUTE',t.add(t.m2('FRACT',t.mul(h,13.)),-.5)); M['hull']=t.end(t.n('BsdfPrincipled',{'Base Color':t.mix(t.mul(wet,.5),c,(.02,.016,.013)),'Roughness':t.map(wet,0,1,.72,.22),'Normal':t.bump(t.add(t.mul(n2,.4),t.map(pl,.44,.5,1,0)),.012,.7)}))
    for k,c0,c1,r in (('wood',(.20,.13,.075),(.42,.30,.19),.75),('rope',(.30,.24,.16),(.46,.38,.27),.9),('skin',(.20,.095,.055),(.30,.15,.09),.6),('kilt',(.62,.58,.50),(.78,.74,.66),.9),('hair',(.012,.010,.009),(.03,.024,.02),.6),('hide',(.10,.055,.03),(.58,.50,.40),.85)):
        t=mat(k); o=t.n('TexCoord',out='Object'); n=t.noise(o,3. if k!='hide' else 2.2,6,.6); M[k]=t.end(t.n('BsdfPrincipled',{'Base Color':t.mix(t.map(n,.40,.60) if k!='hide' else t.map(n,.49,.52),c0,c1),'Roughness':r,'Normal':t.bump(n,.01,.5)}))
    t=mat('linen'); o=t.n('TexCoord',out='UV'); x,y,_=t.sep(o); n=t.noise(o,5.,8,.62); st=t.noise(t.n('VectorMath',{0:o,1:(22,2.2,1)},operation='MULTIPLY'),1.,6,.6); seam=t.map(t.m2('ABSOLUTE',t.add(t.m2('FRACT',t.mul(x,9.)),-.5)),.482,.497); c=t.mix(t.map(t.add(t.mul(n,.6),t.mul(st,.4)),.35,.65),(.50,.41,.29),(.74,.65,.50)); c=t.mix(t.mul(seam,.45),c,(.26,.20,.13)); c=t.mix(t.map(y,.0,.18,.35,0),c,(.33,.26,.18))
    b=t.bump(t.add(st,t.mul(seam,.6)),.02,.5); M['linen']=t.end(t.n('MixShader',{0:.42,1:t.n('BsdfDiffuse',{'Color':c,'Normal':b}),2:t.n('BsdfTranslucent',{'Color':t.mix(.5,c,(.80,.62,.40)),'Normal':b})})); return M
def rod(P,R,m,E,seg=8): v,f,u=tube(np.array(P,float),R,seg); return obj('rod',v,f,m,parent=E,uv=u)
def curve(a,b,sag,n=12): s=np.linspace(0,1,n)[:,None]; p=np.array(a,float)*(1-s)+np.array(b,float)*s; p[:,2]-=sag*4*(s*(1-s))[:,0]; return p
def ball(c,r,m,E,n=14): i=np.linspace(0,np.pi,n); j=np.linspace(0,2*np.pi,2*n,endpoint=False); v=np.stack([np.sin(i)[:,None]*np.cos(j)[None]*r[0]+c[0],np.sin(i)[:,None]*np.sin(j)[None]*r[1]+c[1],np.broadcast_to(np.cos(i)[:,None],(n,2*n))*r[2]+c[2]],-1); return obj('b',v.reshape(-1,3),gridfaces(n,2*n,wrap=True),m,parent=E)
def man(p,face,M,E,pose,rng):
    """a small plain figure, right in outline only: stand, sit, lean or steer"""
    x,y,z=p; c,s=math.cos(face),math.sin(face); W=lambda a,b,h:(x+a*c-b*s,y+a*s+b*c,z+h); k=rng.uniform(.95,1.04); hip=.90*k if pose in('stand','steer','lean') else .42; ln={'stand':.04,'steer':.10,'lean':.32,'sit':.16}[pose]; ch=(ln,0,hip+.50*k); 
    for sd in(-1,1):
        kn=W(.10 if hip>.6 else .40,.11*sd,.48*k if hip>.6 else .44); ft=W(-.05+.12*sd*(hip>.6),.12*sd,.04) if hip>.6 else W(.42,.12*sd,.03); rod([W(0,.09*sd,hip),kn,ft],[.085,.06,.04],M['skin'],E)
        sh=W(ln,.20*sd,hip+.47*k); h={'stand':(ln+.20,.26*sd,hip+.02),'steer':(.55,.10*sd,hip+.28),'lean':(ln+.35,.16*sd,hip+.12),'sit':(.38,.14*sd,hip+.18)}[pose]; el=(ln*.5+.06+h[0]*.25,.29*sd,hip+.20*k); rod([sh,W(*el),W(*h)],[.052,.042,.032],M['skin'],E)
    rod([W(0,0,hip-.05),W(ln*.45,0,hip+.22),W(ln*.9,0,hip+.42),W(ln,0,hip+.52)],[.145,.12,.175,.10],M['skin'],E,10); rod([W(.0,0,hip-.30 if hip>.6 else hip-.08),W(0,0,hip),W(ln*.25,0,hip+.09)],[.20,.165,.13],M['kilt'],E,10); rod([W(ln,0,hip+.5),W(ln*1.1,0,hip+.66*k)],[.055,.05],M['skin'],E); hd=W(ln*1.15+.02,0,hip+.76*k); ball(hd,(.095,.085,.12),M['skin'],E); q=W(ln*1.15-.02,0,hip+.795*k); ball(q,(.105,.098,.11),M['hair'],E); rod([q,W(ln-.10,0,hip+.62),W(ln-.14,0,hip+.42)],[.06,.05,.015],M['hair'],E,6)
def bird(c,k,m,E):
    """small carved swallow, wings half raised, facing the bow"""
    V=[(.24,0,.02),(.05,.05,.05),(-.10,.03,.03),(-.34,.05,.0),(-.34,-.05,.0),(-.10,-.03,.03),(.05,-.05,.05),(.0,0,-.05)]; F=[[0,1,7,7],[1,2,7,7],[2,3,7,7],[3,4,7,7],[4,5,7,7],[5,6,7,7],[6,0,7,7],[0,6,1,1],[6,5,2,1],[5,4,3,2]]; W=[(.08,.03,.03),(-.10,.03,.02),(-.20,.20,.27),(-.08,.22,.33)]
    for sd in(1,-1): n=len(V); V=V+[(x,y*sd,z+.02*k) for x,y,z in W]; F=F+[[n,n+1,n+2,n+3]]
    obj('bird',np.array(V)*1.15+np.asarray(c),np.array(F),m,parent=E,smooth=False)
def rail():
    """our own boat for the 30 km view: a worn rail rising to the stern post at the left, close to the lens and out of focus"""
    M=mats(); q_=mat('oldwood'); o_=q_.n('TexCoord',out='Object'); n_=q_.noise(q_.n('VectorMath',{0:o_,1:(4,4,30)},operation='MULTIPLY'),1.,6,.6); M['wood']=q_.end(q_.n('BsdfPrincipled',{'Base Color':q_.mix(q_.map(n_,.35,.65),(.030,.020,.013),(.085,.058,.038)),'Roughness':.8,'Normal':q_.bump(n_,.006,.8)})); M['rope']=M['wood']; t=np.linspace(0,1,60); P=np.stack([-1.02+.95*t+.35*t**2,1.02+.42*t+.30*t*t,3.2-.20-.15*t+.34*(1-t)**4],-1)
    for dz,r_ in((0,.034),(-.12,.022)): v,f,u=tube(P+np.array([0,0,dz]),r_,14); obj('rail',v,f,M['wood'],uv=u)
    for i in(14,26,38,50): v,f,u=tube(np.stack([P[i]+(0,0,.02),P[i]+(0,.01,-.62)]),.016,10); obj('post',v,f,M['wood'],uv=u)
    q=P[8]; s=np.linspace(0,5*2*math.pi,160); v,f,u=tube(np.stack([q[0]+.10*(s/s[-1]-.5),q[1]+.040*np.cos(s),q[2]+.040*np.sin(s)],-1),.009,6); obj('lash',v,f,M['rope'],uv=u)
def build(seed=4,wind=1.):
    """returns the empty that carries the ship; bow at +x"""
    M=mats(); r=np.random.default_rng(seed); E=bpy.data.objects.new('ship',None); bpy.context.scene.collection.objects.link(E); P,T,U=hull(); N=P.shape; band=np.abs(U); F=gridfaces(*N[:2]); w=.010*nz.fbm(P,1.2,3,seed=3); P=P+np.stack([0*w,np.sign(U)*w,w],-1); obj('hull',P.reshape(-1,3),F,M['hull'],parent=E,attrs=dict(band=band.ravel()))
    I=P.copy(); I[...,1]*=.95; I[...,2]=np.maximum(I[...,2]+.03,.34); I[...,2]=np.minimum(I[...,2],np.maximum(sheer(T)-.0,.34)); obj('inside',I.reshape(-1,3),F[:,::-1],M['wood'],parent=E)
    for sd in(0,-1): rod(P[:,sd]+np.array([0,0,.02]),.055,M['wood'],E); q=P[::1,sd].copy(); q[:,2]+=.42*np.clip(1-np.abs(T[:,0])**6,0,1); rod(q[25:-25],.030,M['wood'],E); [rod([P[i,sd],q[i]],.024,M['wood'],E,6) for i in range(26,124,5)]
    for x in np.linspace(-8.5,8.5,12): b=float(beam(np.array(x/L))); rod([(x,-b,.62+.18*(x/L)**2),(x,b,.62+.18*(x/L)**2)],.075,M['wood'],E)
    bow=np.array([L-.1,0,float(sheer(np.array(1.)))]); rod([bow+(-1.2,0,-1.35),bow+(.2,0,.10),bow+(1.7,0,1.05),bow+(3.2,0,1.75)],[.085,.075,.05,.022],M['wood'],E); [bird(bow+np.array([dx,0,dz]),k_,M['kilt'],E) for k_,(dx,dz) in enumerate(((1.7,1.16),(2.45,1.53),(3.2,1.84)))]
    st=np.array([-L+.1,0,float(sheer(np.array(-1.)))]); rod([st+(.7,0,-1.),st,st+(-.15,0,.55),st+(.25,0,.95)],[.08,.09,.07,.03],M['wood'],E); q=np.array([(-L-.9,-.28,.10),(-L-.9,.28,.10),(-L+2.4,.45,.16),(-L+2.4,-.45,.16)]); obj('ledge',np.r_[q,q+(0,0,.09)],np.array([[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]),M['wood'],parent=E,smooth=False)
    # bow wave and wash: broken white water standing against the hull, since flat foam vanishes at this low angle
    t=mat('wash'); g=t.n('TexCoord',out='Object'); a1=t.noise(t.n('VectorMath',{0:g,1:(1.,1.,2.2)},operation='MULTIPLY'),2.6,8,.68); hh=t.attr('hh'); t.end(t.n('MixShader',{0:t.map(t.add(a1,t.mul(hh,-.42)),.36,.44),1:t.n('BsdfTransparent',{'Color':(1,1,1,1)}),2:t.n('BsdfPrincipled',{'Base Color':(.78,.80,.80,1),'Roughness':.75})}))
    x=np.linspace(10.9,-15.5,260); v=np.linspace(0,1,12); X_,V_=np.meshgrid(x,v,indexing='ij'); hg=.62*np.exp(-((X_-9.2)/1.5)**2)+.26*np.exp(-np.clip(9-X_,0,99)/5.5)+.13+.12*np.exp(-((X_+11.5)/2.)**2); hg=hg*(1+.35*nz.fbm(np.stack([X_*1.,0*X_,0*X_],-1),1.4,4,seed=8))*np.clip((X_+15.5)/3.5,0,1)*1.7
    for sd in(-1,1): yb=beam(np.clip(X_/L,-1,1))*.86*np.clip((X_+13)/3,.0,1)+.10+.30*V_*(1-V_)*np.exp(-((X_-8.5)/2.5)**2)+.16*(1-V_); obj('wash',np.stack([X_,sd*yb,-.12+V_*hg],-1).reshape(-1,3),gridfaces(260,12),t.m,parent=E,attrs=dict(hh=V_.ravel()))
    # stern cabin: poles and hide panels
    cx,cw,cz=-8.2,.65,.95; 
    for a in(-.75,0,.75):
        for sd in(-1,1): rod([(cx+a,cw*sd,cz-.3),(cx+a,cw*sd*.97,cz+1.65)],.025,M['wood'],E,6)
    for sd in(-1,1): xs=np.linspace(-.78,.78,40); zs=np.linspace(0,1,14); X,Z=np.meshgrid(xs,zs,indexing='ij'); top=1.22+.10*np.abs(np.sin(X*6.)); V=np.stack([cx+X,cw*sd+.03*np.sin(X*5+Z*3),cz+.12+Z*top],-1); obj('hide',V.reshape(-1,3),gridfaces(40,14),M['hide'],parent=E)
    # mast, sail, rigging
    mx=.6; H=8.6; rod([(mx,0,.0),(mx+.03,0,4.5),(mx,0,H)],[.14,.12,.075],M['wood'],E); hw=5.6; zt=7.7; zb=2.35; yaw=math.radians(38); cy,sy=math.cos(yaw),math.sin(yaw)       # the yard is braced round, 27 degrees off the ship's length
    A=lambda s,z,b:np.stack([mx+.12+b*sy+s*cy,s*sy-b*cy-.1,z],-1)
    n,m=110,60; s=np.linspace(-1,1,n); v=np.linspace(0,1,m); S,V=np.meshgrid(s,v,indexing='ij'); arc=lambda q:.16*(1-q*q); Zt=zt+arc(S)*1.2; Zb=zb+arc(S)*-1.6; Z=Zb+(Zt-Zb)*V; belly=2.05*wind*(1-S**2)**.75*np.sin(np.pi*np.clip(V*.9+.06,0,1))**.8+.035*np.sin(S*31+2*V)*(np.exp(-V*5)+np.exp(-(1-V)*5))+.07*nz.fbm(np.stack([S*5,V*3,0*S],-1),1.6,4,seed=6)+.05*np.sin((S*9+V*3.2*np.sign(S)))*np.abs(S); SS=S*hw*(1-.075*np.sin(np.pi*V)**.8); obj('sail',A(SS,Z,belly).reshape(-1,3),gridfaces(n,m),M['linen'],parent=E,uv=np.stack([(S+1)/2,V],-1).reshape(-1,2))
    k=np.linspace(-1.04,1.04,30); rod(A(k*hw,zt+arc(k)*1.2+.05,0*k),.075*(1.15-np.abs(k)**2*.6),M['wood'],E); rod(A(k*hw,zb-arc(k)*1.6-.05,0*k),.065*(1.15-np.abs(k)**2*.6),M['wood'],E); R=lambda a,b,sg=.03,w=.016:rod(curve(a,b,sg),w,M['rope'],E,5); top=(mx,0,H-.1)
    for q in np.linspace(-.98,.98,11):
        if abs(q)>.05: R(top,A(np.array(q*hw),np.array(zt+arc(q)*1.2+.08),0*q)); R(tuple(np.array(top)-(0,0,.3)),A(np.array(q*hw),np.array(zb-arc(q)*1.6),0*q),.05,.012) if abs(q)>.5 else 0
    R(top,(L*.93,0,3.0),.12,.022); R(top,(-L*.90,0,2.7),.18,.022); [R(top,(mx+dx,sd*1.6,.95),.04,.018) for sd in(-1,1) for dx in(-1.6,1.3)]; [R(tuple(A(np.array(sd*hw),np.array(zb),np.array(0.))),(-6.4,sd*1.3,1.1),.12,.014) for sd in(-1,1)]
    # steering oar on the lee quarter, people, a few jars and bundles
    rod([(-9.0,1.15,2.45),(-9.9,1.55,.9),(-11.2,2.0,-.75)],[.04,.05,.05],M['wood'],E); q=np.array([(-10.6,1.78,-.05),(-11.0,2.12,-.02),(-11.9,2.42,-1.1),(-11.5,2.08,-1.15)]); obj('blade',np.r_[q,q+(0,.0,.05)],np.array([[0,3,2,1],[4,5,6,7]]),M['wood'],parent=E)
    man((-9.45,.85,.72),0.,M,E,'steer',r); man((-7.4,.0,.62),.1,M,E,'sit',r); man((-4.6,.9,.58),2.6,M,E,'stand',r); man((-2.6,-1.0,.58),-1.5,M,E,'lean',r); man((3.4,.7,.58),.3,M,E,'stand',r); man((5.0,-.6,.6),2.9,M,E,'sit',r); man((6.6,.35,.66),0.,M,E,'lean',r); man((-5.6,-.7,.6),.6,M,E,'sit',r)
    for x,y,s in((1.9,.5,.30),(2.3,-.3,.34),(1.6,-.8,.28),(-1.2,.6,.33),(-1.8,.1,.30),(2.8,.4,.26)): rod([(x,y,.45),(x,y,.6+s*.5),(x,y,.75+s),(x,y,.85+s*1.3)],[s*.35,s*.85,s*.75,s*.35],M['skin'],E,12)
    return E
def place(E,S,t,D=110.,az=-6.,head=78.,speed=2.6,t0=0.):
    """set on the water D metres out, az degrees right of the view, bow pointing `head` degrees right of straight away; rolls and pitches with the sea"""
    import ocean; a=math.radians(az); h=math.radians(head); d=np.array([math.sin(h),math.cos(h)]); c=np.array([D*math.sin(a),D*math.cos(a)])+d*speed*(t-t0); s=np.array([d[1],-d[0]]); q=np.array([c+d*7,c-d*7,c+s*2,c-s*2,c]); z=ocean.height_only(t,q[:,0].astype(np.float32),q[:,1].astype(np.float32),which=(0,1)); pitch=math.atan2(z[1]-z[0],14.)*.7; roll=math.atan2(z[2]-z[3],4.)*.35+math.radians(3.5); lift=float(z.mean())-(D*D)/(2*6.371e6*1.16)
    E.matrix_world=Matrix.Translation((c[0],c[1],lift+.05))@Matrix.Rotation(math.pi/2-h,4,'Z')@Matrix.Rotation(pitch,4,'Y')@Matrix.Rotation(-roll,4,'X'); return c,d
def wake(c,d):
    """foam: a curl at the bow, a thin line along the side, a broken trail astern"""
    def f(x,y,t,z):
        X=(x-c[0])*d[0]+(y-c[1])*d[1]; Y=(x-c[0])*-d[1]+(y-c[1])*d[0]; P=np.stack([x,y,0*x],-1); n=nz.fbm(P,2.4,4,.55,seed=5); T=np.clip(X/12.,-1,1); b=beam(T)*.80+.05; e=np.abs(Y)-b; side=np.exp(-(e/.42)**2)*(np.abs(X)<11.4)*(.55+.75*np.exp(-((X-8.0)/2.8)**2)); aft=-(X+10.); trail=np.where(aft>0,np.exp(-(Y/(.9+aft*.045))**2)*np.exp(-aft/24.),0)*1.0; v=np.where(X<9,np.exp(-((np.abs(Y)-(9-X)*.30-.6)/(.30+(9-X)*.02))**2)*np.exp(-(9-X)/12.),0)*.75; return np.clip((np.maximum(np.maximum(side,trail),v))*(.95+.75*n),0,1)
    return f
