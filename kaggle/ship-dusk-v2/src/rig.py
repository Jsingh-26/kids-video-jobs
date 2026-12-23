"""Mast, yard, boom, sail and ropes. Everything in ship space; the sail frame is braced round the mast."""
import numpy as np, math, bpy
from util import *; from cfg import *; import sailsim as ss, hull, crew
BR=math.radians(25); MX=.35
AX=np.array([-math.sin(BR),math.cos(BR),0]); NN=np.array([math.cos(BR),math.sin(BR),0]); ORG=np.array([MX+.24,0,0])
def S2L(p): p=np.asarray(p,float); return ORG+p[...,:1]*AX+p[...,1:2]*NN+p[...,2:]*np.array([0,0,1.])
MASTTOP=np.array([MX-.02,0,8.75])
def sailmat():
    t=mat('sail'); uv=t.uv(); x,y,_=t.sep(uv); n1=t.noise(uv,.55,6,.6); n2=t.noise(uv,3.2,7,.62); P=1.12
    c=t.m2('DIVIDE',x,P); i=t.m2('FLOOR',c); fr=t.m2('SUBTRACT',c,i); rid=t.white(t.xyz(i,2,0)); d=t.mul(t.m2('MINIMUM',fr,t.m2('SUBTRACT',1,fr)),P); seam=t.map(d,.012,.026,1,0)
    hs=t.m2('DIVIDE',t.add(y,t.mul(rid,1.7)),2.6); hd=t.mul(t.m2('MINIMUM',t.m2('FRACT',hs),t.m2('SUBTRACT',1,t.m2('FRACT',hs))),2.6); seam=t.m2('MAXIMUM',seam,t.mul(t.map(hd,.010,.022,1,0),t.mul(t.map(rid,.55,.56),.55)))
    ex=t.map(t.m2('ABSOLUTE',x),4.55,4.72); edge=t.m2('MAXIMUM',ex,t.m2('MAXIMUM',t.map(y,.05,.12,1,0),t.map(y,5.14,5.2)))
    slub=t.noise(t.xyz(t.mul(x,3),t.mul(y,90),0),1.,3,.6); warp=t.noise(t.xyz(t.mul(x,90),t.mul(y,3),0),1.,3,.6); wv=t.add(t.mul(slub,.5),t.mul(warp,.5))
    stain=t.map(t.add(t.mul(n1,.7),t.mul(n2,.3)),.40,.66); low=t.map(y,0,1.6,1,0)
    col=t.mix(t.mul(rid,.8),(.47,.385,.27),(.56,.475,.35)); col=t.mix(t.mul(stain,.55),col,(.30,.215,.13)); col=t.mix(t.mul(low,.35),col,(.24,.17,.11)); col=t.mix(t.mul(t.add(wv,-.3),.35),col,(.36,.28,.19))
    pt=0.                      # sewn-on patches, each a second layer of cloth
    for cx,cy,hw_,hh,ro in((3.92,1.0,.50,.34,.015),(-2.80,3.35,.40,.27,-.02)):
        px=t.add(t.mul(t.add(x,-cx),math.cos(ro)),t.mul(t.add(y,-cy),math.sin(ro))); py=t.add(t.mul(t.add(y,-cy),math.cos(ro)),t.mul(t.add(x,-cx),-math.sin(ro))); dd=t.m2('MINIMUM',t.m2('SUBTRACT',hw_,t.m2('ABSOLUTE',px)),t.m2('SUBTRACT',hh,t.m2('ABSOLUTE',py))); wob=t.mul(t.add(n2,-.5),.05); dd=t.add(dd,wob); pt=t.m2('MAXIMUM',pt,t.add(t.mul(t.map(dd,-.006,.006),.15),t.mul(t.mul(t.map(dd,-.006,.006),t.map(dd,.030,.018)),t.mul(t.map(n2,.35,.6),.22))))
    band=t.noise(t.xyz(t.mul(x,.15),t.mul(y,2.3),t.mul(rid,9)),1.6,5,.6); big=t.noise(uv,.28,4,.55,.6)
    thick=t.m2('MAXIMUM',t.m2('MAXIMUM',seam,edge),pt)
    trc=t.mix(t.mul(stain,.6),(.66,.49,.30),(.42,.265,.13)); trc=t.mix(t.mul(low,.4),trc,(.30,.16,.07)); trc=t.mix(t.map(wv,.35,.65),t.mix(1.,trc,(.8,.78,.74),'MULTIPLY'),trc); trc=t.mix(1.,trc,t.mix(t.map(t.add(t.mul(band,.45),t.mul(big,.55)),.36,.64),(.62,.56,.50),(1.22,1.20,1.16)),'MULTIPLY'); trc=t.mix(t.mul(thick,.75),trc,(.07,.035,.015)); trc=t.mix(.6,trc,t.mix(rid,(.74,.72,.70),(1.1,1.1,1.1)),'MULTIPLY')
    nb=t.bump(t.add(t.mul(wv,.12),t.add(t.mul(n2,.8),t.mul(thick,.35))),.012,.8)
    dif=t.n('BsdfPrincipled',{'Base Color':col,'Roughness':.92,'Normal':nb,'Specular IOR Level':.2}); ns=t.m2('MAXIMUM',t.m2('ABSOLUTE',t.n('VectorMath',{0:t.n('NewGeometry',out=1),1:tuple(SUN)},operation='DOT_PRODUCT',out=1)),.25); path=t.m2('EXPONENT',t.mul(t.m2('SUBTRACT',t.m2('DIVIDE',.95,ns),1.),-1.2)); trc=t.n('VectorMath',{0:trc,'Scale':t.m2('MINIMUM',path,1.25)},operation='SCALE')
    tr=t.n('BsdfTranslucent',{'Color':trc,'Normal':nb}); 
    a=t.n('MixShader',{0:.52,1:dif,2:tr}); geo=t.n('NewGeometry',out=None); vm=lambda op,p,q,o:t.n('VectorMath',{0:p,1:q},operation=op,out=o); cs=vm('DOT_PRODUCT',geo.outputs['Incoming'],tuple(-SUN),1); th=t.mul(t.m2('ARCCOSINE',t.m2('MINIMUM',cs,1.)),57.2958)
    halo=t.add(t.mul(t.m2('EXPONENT',t.mul(t.mul(th,th),-1/(2*.75**2))),5.),t.add(t.mul(t.m2('EXPONENT',t.mul(th,-1/1.4)),1.9),t.mul(t.m2('EXPONENT',t.mul(th,-1/5.)),.55)))
    gl=t.n('Emission',{'Color':t.mix(t.mul(t.map(th,0,3,1,0),.55),t.mix(1.,trc,(1.45,.98,.60),'MULTIPLY'),(1.,.74,.42)),'Strength':t.mul(halo,t.mul(t.map(wv,.3,.7,.7,1.25),t.m2('SUBTRACT',1,t.mul(thick,.7))))}); a=t.n('AddShader',{0:a,1:gl}); return t.end(a)   # threads scatter the sun forward: a soft hot spot where it stands behind the cloth
def ropemat():
    t=mat('rope'); x,y,_=t.sep(t.uv()); tw=t.m2('SINE',t.mul(t.add(t.mul(x,9.),t.mul(y,1.)),2*math.pi*3)); g=t.noise(t.xyz(t.mul(x,2),y,t.attr('part')),6,6)
    return t.end(t.n('BsdfPrincipled',{'Base Color':t.mix(t.map(g,.3,.7),(.085,.055,.030),(.24,.17,.10)),'Roughness':.95,'Normal':t.bump(t.add(t.mul(tw,.5),g),.010,1.)}))
def creases(A,na,nb):
    """what the cloth solver is too coarse for: hollow side edges, puckers at every lashing, creases fanning from the corners"""
    D=A.reshape(len(A),na,nb,3).copy(); u=np.linspace(-.5,.5,na)[:,None]; q=np.linspace(0,1,nb)[None]; X=u*9.5; Z=q*5.25; r=np.random.default_rng(9)
    D[...,0]-=np.sign(u)*(.20+.05*np.sin(np.arange(len(A))/FPS*1.3)[:,None,None])*(4*q*(1-q))**.8*np.abs(2*u)**5+np.sign(u)*.03*np.sin(q*17+u)*np.abs(2*u)**6
    ph=lambda n:np.interp(np.linspace(0,1,na),np.linspace(0,1,n),np.cumsum(r.uniform(.6,1.4,n)))[:,None]; a=lambda n:np.interp(np.linspace(0,1,na),np.linspace(0,1,n),r.uniform(.35,1.3,n))[:,None]
    P=.030*a(30)*np.exp(-(5.25-Z)/(.55*a(30)))*np.cos(2*np.pi*ph(30))+.034*a(19)*np.exp(-Z/(.60*a(19)))*np.cos(2*np.pi*ph(19))
    for cx,cz,n,w in((-4.7,0,8,1.9),(4.7,0,9,2.1),(-4.6,5.25,7,1.6),(4.6,5.25,8,1.7)):
        dx,dz=np.abs(X-cx),np.abs(Z-cz); R=np.hypot(dx,dz)+1e-3; th=np.arctan2(dz,dx); P=P+.040*np.exp(-R/w)*np.minimum(R/.25,1)*np.cos(n*2*th+.5*np.sin(5*th+cx)+R*.5)
    # wind never holds still: the free side edges shiver and a slow swell runs through the cloth
    t=(np.arange(len(A))/FPS)[:,None,None]; mid=(4*q*(1-q))**.7; gust=1+.6*np.sin(t*1.25+.5); D[...,1]+=P+mid*np.abs(2*u)**4*gust*(.050*np.sin(q*10-t*8.5+np.sign(u)*1.3)+.022*np.sin(q*23+t*15.+u))+mid*(1-np.abs(2*u)**4)*(.030*np.sin(u*7+q*4-t*3.4)+.014*np.sin(u*17-q*6-t*6.1)); return D.reshape(A.shape).astype(np.float32)
class Rig:
    def __init__(s,ship,spar):
        s.na,s.nb=ss.NA,ss.NB; s.A=creases(np.load('sail.npy'),s.na,s.nb); F=gridfaces(s.na,s.nb); V=S2L(s.A[0]); 
        u=np.linspace(-.5,.5,s.na); q=np.linspace(0,1,s.nb); U,Q=np.meshgrid(u,q,indexing='ij'); uv=np.stack([U*9.5,Q*5.25],-1).reshape(-1,2)
        s.sail=obj('sail',V,F,sailmat(),ship,uv); m=s.sail.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=1; s.sail.data.attributes.new('velocity','FLOAT_VECTOR','POINT')
        s.ship=ship; a=np.linspace(-5.05,5.05,70); parts=[]
        zy=ss.yard_z(a); parts.append(tube(S2L(np.c_[a,0*a+.02,zy]),.105*(1-.42*np.abs(a/5.05)**1.6),12))
        a2=np.linspace(-4.95,4.95,60); zb=ss.boom_z(a2); parts.append(tube(S2L(np.c_[a2,0*a2+.02,zb]),.085*(1-.35*np.abs(a2/4.95)**1.6),12))
        q=np.linspace(0,1,50); parts.append(tube(np.c_[MX+.03*np.sin(q*3),0*q,-.4+q*9.1],.165-.065*q**1.3,14)); parts.append(tube([[MX-.02,0,8.45],[MX-.02,0,8.62]],[.17,.17],12))
        v,f,uv,pt=merge(parts); obj('spars',v,f,spar,ship,uv,attrs={'part':pt+20})
        s.rm=ropemat(); s.names=[]; s.defs(); s.robj=None; s.set(1)
    def defs(s):
        s.L=[]; T=MASTTOP; add=lambda a,b,r,sag,sway=0.: s.L.append((np.asarray(a,float),b if callable(b) else np.asarray(b,float),r,sag,sway))
        rail=lambda x,sd,dz=.0: (lambda yz:[x,sd*(yz[0]-.02),yz[1]+dz])(hull.section(np.float64(x/hull.L),1.))
        # stays and the few shrouds
        add(T-[0,0,.25],[7.46,0,2.35],.021,.07); add(T-[0,0,.22],[-7.42,0,2.25],.021,.10)
        for sd in(1,-1):
            for x in(-1.0,): add(T-[0,0,.35],rail(x,sd,.05),.017,.05)
        # boom lifts: a fan from the masthead; yard lifts; halyards
        for a in(-4.75,-2.3,2.3,4.75): add(T-[0,0,.42],S2L([a,.02,ss.boom_z(a)+.08]),.0115,.05+.02*abs(a)/4,.4)
        for a in(-3.6,3.6): add(T-[0,0,.10],S2L([a,.02,ss.yard_z(a)+.09]),.013,.04)
        add([MX-.15,.05,8.3],[-1.2,.35,.95],.016,.06,.3);
        # braces (yard ends to the stern) and sheets (boom ends)
        for a in(-4.95,4.95): sd=np.sign(a); add(S2L([a,.02,ss.yard_z(a)]),rail(-6.75,sd,.1),.0125,.38,1.)
        for a in(-4.85,4.85): sd=np.sign(a); add(S2L([a,.02,ss.boom_z(a)]),crew.sheet_hand if sd>0 else rail(-4.2,sd,.1),.0135,.10 if sd>0 else .22,1.)     # the near sheet runs to the helmsman's hand
        add(S2L([4.85,.02,ss.boom_z(4.85)]),rail(3.9,1,.1),.012,.55,1.6)     # a slack line that swings
        s.defs_n=len(s.L)
    def ropes(s,f):
        t=(f-1)/FPS; P=[]
        for i,(a,b,r,sag,sw) in enumerate(s.L):
            if callable(b): b=b(t)
            q=np.linspace(0,1,48); bow=4*q*(1-q); ph=i*1.7; w=2*math.pi/(1.4+1.6*min(sag,.6)); d=b-a; d=d/np.linalg.norm(d); side=np.cross(d,[0,0,1.]); side/=np.linalg.norm(side)+1e-6
            off=sag*bow*(1+.10*sw*math.sin(w*t+ph)); lat=sw*sag*.34*bow*math.sin(w*t*.93+ph)+.006*np.sin(2*np.pi*q*2)*math.sin(7*t+ph)*(sw>0)
            off=off+.05*bow*min(np.linalg.norm(b-a)/8,1); rr=np.random.default_rng(300+i); wob=np.interp(q*47,np.arange(48),rr.normal(size=48)); L_=a+(b-a)*q[:,None]-np.array([0,0,1.])*off[:,None]+side*lat[:,None]; P.append(tube(L_,r*(1+.10*wob),7))
            for e_,p0,d0 in((0,L_[1],L_[1]-L_[0]),(1,L_[-2],L_[-2]-L_[-1])):      # knots, and tails left hanging in the wind
                d0=d0/np.linalg.norm(d0); kq=np.linspace(-1,1,7); P.append(tube(p0+d0*kq[:,None]*r*3.2,r*(1.0+1.35*np.sqrt(np.maximum(1-kq*kq,0))),7))
                if e_==1 and r<.02:
                    ln=rr.uniform(.18,.55); tq=np.linspace(0,1,10)[:,None]; sw_=.25*math.sin(2.2*t+i)+.35; P.append(tube(p0+ln*(np.array([.55*sw_,.25*sw_*math.sin(1.7*t+i*2),0])*tq**1.5-np.array([0,0,.92])*tq),r*.8,6))
        # lacing: sail head to yard, foot to boom, and the bolt rope
        G=S2L(s.sailco(f)).reshape(s.na,s.nb,3)
        for k in np.linspace(1,s.na-2,27).astype(int):
            c=S2L(np.array([s.lerp(f)[k*s.nb+s.nb-1,0],.02,0])); 
            p=G[k,-1]; yc=p+np.array([0,0,.10]); th=np.linspace(0,2*np.pi,11); h_=np.random.default_rng(int(k)).normal(size=4); P.append(tube(yc-np.array([0,0,.02])+(.122+.016*h_[0])*(np.cos(th)[:,None]*NN+np.sin(th)[:,None]*np.array([0,0,1.]))+AX*(.035*h_[1]*np.sin(th)+.02*h_[2])[:,None],.0085+.0015*h_[3],5))
        for k in [int(round(i)) for i in np.linspace(0,s.na-1,19)]:
            p=G[k,0]; th=np.linspace(0,2*np.pi,11); P.append(tube(p-np.array([0,0,.10])+.115*(np.cos(th)[:,None]*NN+np.sin(th)[:,None]*np.array([0,0,1.])),.0085,5))
        for e in(G[0],G[-1],G[:,0],G[:,-1]): P.append(tube(e,.017,6))
        return merge(P)
    def lerp(s,f): f=np.clip(f-1,0,len(s.A)-1.001); i=int(f); a=f-i; return s.A[i]*(1-a)+s.A[i+1]*a
    def sailco(s,f): return s.lerp(f)
    def set(s,f):
        V=S2L(s.lerp(f)).astype(np.float32); v2=S2L(s.lerp(f+.5)); v1=S2L(s.lerp(f-.5)) if f>1.5 else V*2-v2; me=s.sail.data; me.vertices.foreach_set('co',V.ravel()); me.attributes['velocity'].data.foreach_set('vector',((v2-v1)*FPS).astype(np.float32).ravel()); me.update()
        v,fa,uv,pt=s.ropes(f); va=s.ropes(f-.5)[0]; vb=s.ropes(f+.5)[0]
        if s.robj: s.robj.data.vertices.foreach_set('co',v.astype(np.float32).ravel()); s.robj.data.attributes['velocity'].data.foreach_set('vector',((vb-va)*FPS).astype(np.float32).ravel()); s.robj.data.update()
        else: s.robj=obj('ropes',v,fa,s.rm,s.ship,uv,attrs={'part':pt,'velocity':(vb-va)*FPS})
