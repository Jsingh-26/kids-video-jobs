"""Mast, yard, boom, sail and ropes. Everything in ship space; the sail frame is braced round the mast."""
import numpy as np, math, bpy
from util import *; from cfg import *; import sailsim as ss, hull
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
    thick=t.m2('MAXIMUM',seam,edge)
    trc=t.mix(t.mul(stain,.6),(.62,.42,.22),(.36,.20,.085)); trc=t.mix(t.mul(low,.4),trc,(.30,.16,.07)); trc=t.mix(t.map(wv,.35,.65),t.mix(1.,trc,(.8,.78,.74),'MULTIPLY'),trc); trc=t.mix(t.mul(thick,.5),trc,(.07,.035,.015)); trc=t.mix(.6,trc,t.mix(rid,(.74,.72,.70),(1.1,1.1,1.1)),'MULTIPLY')
    nb=t.bump(t.add(t.mul(wv,.12),t.add(t.mul(n2,.8),t.mul(thick,.35))),.012,.8)
    dif=t.n('BsdfPrincipled',{'Base Color':col,'Roughness':.92,'Normal':nb,'Specular IOR Level':.2}); tr=t.n('BsdfTranslucent',{'Color':trc,'Normal':nb}); 
    a=t.n('MixShader',{0:.52,1:dif,2:tr}); hole=t.n('BsdfTransparent',{'Color':(1.,.62,.30,1)}); a=t.n('MixShader',{0:t.mul(t.map(wv,.52,.70),.030),1:a,2:hole}); return t.end(a)
def ropemat():
    t=mat('rope'); x,y,_=t.sep(t.uv()); tw=t.m2('SINE',t.mul(t.add(t.mul(x,9.),t.mul(y,1.)),2*math.pi*3)); g=t.noise(t.xyz(t.mul(x,2),y,t.attr('part')),6,6)
    return t.end(t.n('BsdfPrincipled',{'Base Color':t.mix(t.map(g,.3,.7),(.085,.055,.030),(.24,.17,.10)),'Roughness':.95,'Normal':t.bump(t.add(t.mul(tw,.5),g),.010,1.)}))
class Rig:
    def __init__(s,ship,spar):
        s.A=np.load('sail.npy'); s.na,s.nb=ss.NA,ss.NB; F=gridfaces(s.na,s.nb); V=S2L(s.A[0]); 
        u=np.linspace(-.5,.5,s.na); q=np.linspace(0,1,s.nb); U,Q=np.meshgrid(u,q,indexing='ij'); uv=np.stack([U*9.5,Q*5.25],-1).reshape(-1,2)
        s.sail=obj('sail',V,F,sailmat(),ship,uv); m=s.sail.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=1; s.sail.data.attributes.new('velocity','FLOAT_VECTOR','POINT')
        s.ship=ship; a=np.linspace(-5.05,5.05,70); parts=[]
        zy=ss.yard_z(a); parts.append(tube(S2L(np.c_[a,0*a+.02,zy]),.105*(1-.42*np.abs(a/5.05)**1.6),12))
        a2=np.linspace(-4.95,4.95,60); zb=ss.boom_z(a2); parts.append(tube(S2L(np.c_[a2,0*a2+.02,zb]),.085*(1-.35*np.abs(a2/4.95)**1.6),12))
        q=np.linspace(0,1,50); parts.append(tube(np.c_[MX+.03*np.sin(q*3),0*q,-.4+q*9.1],.165-.065*q**1.3,14)); parts.append(tube([[MX-.02,0,8.45],[MX-.02,0,8.62]],[.17,.17],12))
        v,f,uv,pt=merge(parts); obj('spars',v,f,spar,ship,uv,attrs={'part':pt+20})
        s.rm=ropemat(); s.names=[]; s.defs(); s.robj=None; s.set(1)
    def defs(s):
        s.L=[]; T=MASTTOP; add=lambda a,b,r,sag,sway=0.: s.L.append((np.asarray(a,float),np.asarray(b,float),r,sag,sway))
        rail=lambda x,sd,dz=.0: (lambda yz:[x,sd*(yz[0]-.02),yz[1]+dz])(hull.section(np.float64(x/hull.L),1.))
        # stays and the few shrouds
        add(T-[0,0,.25],[7.05,0,2.25],.021,.07); add(T-[0,0,.22],[-6.85,0,2.2],.021,.10)
        for sd in(1,-1):
            for x in(-1.25,-.35): add(T-[0,0,.35],rail(x,sd,.05),.017,.05)
        # boom lifts: a fan from the masthead; yard lifts; halyards
        for a in(-4.75,-3.35,-1.9,1.9,3.35,4.75): add(T-[0,0,.42],S2L([a,.02,ss.boom_z(a)+.08]),.0115,.05+.02*abs(a)/4,.4)
        for a in(-3.6,3.6): add(T-[0,0,.10],S2L([a,.02,ss.yard_z(a)+.09]),.013,.04)
        add([MX-.15,.05,8.3],[-1.2,.35,.95],.016,.06,.3); add([MX-.15,-.05,8.3],[-1.35,-.3,.95],.016,.10,.5)
        # braces (yard ends to the stern) and sheets (boom ends)
        for a in(-4.95,4.95): sd=np.sign(a); add(S2L([a,.02,ss.yard_z(a)]),rail(-5.3,sd,.1),.0125,.38,1.)
        for a in(-4.85,4.85): sd=np.sign(a); add(S2L([a,.02,ss.boom_z(a)]),rail(-3.4 if sd>0 else -4.2,sd,.1),.0135,.22,1.)
        add(S2L([4.85,.02,ss.boom_z(4.85)]),rail(3.9,1,.1),.012,.55,1.6)     # a slack line that swings
        s.defs_n=len(s.L)
    def ropes(s,f):
        t=(f-1)/FPS; P=[]
        for i,(a,b,r,sag,sw) in enumerate(s.L):
            q=np.linspace(0,1,48); bow=4*q*(1-q); ph=i*1.7; w=2*math.pi/(1.4+1.6*min(sag,.6)); d=b-a; d=d/np.linalg.norm(d); side=np.cross(d,[0,0,1.]); side/=np.linalg.norm(side)+1e-6
            off=sag*bow*(1+.10*sw*math.sin(w*t+ph)); lat=sw*sag*.34*bow*math.sin(w*t*.93+ph)+.006*np.sin(2*np.pi*q*2)*math.sin(7*t+ph)*(sw>0)
            P.append(tube(a+(b-a)*q[:,None]-np.array([0,0,1.])*off[:,None]+side*lat[:,None],r,7))
        # lacing: sail head to yard, foot to boom, and the bolt rope
        G=S2L(s.sailco(f)).reshape(s.na,s.nb,3)
        for k in np.linspace(1,s.na-2,27).astype(int):
            c=S2L(np.array([s.lerp(f)[k*s.nb+s.nb-1,0],.02,0])); 
            p=G[k,-1]; yc=p+np.array([0,0,.10]); th=np.linspace(0,2*np.pi,11); P.append(tube(yc-np.array([0,0,.02])+.125*(np.cos(th)[:,None]*NN+np.sin(th)[:,None]*np.array([0,0,1.])),.0085,5))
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
