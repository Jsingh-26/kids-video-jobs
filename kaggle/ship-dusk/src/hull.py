"""Uluburun-type hull: ~15 x 5 m, flush cedar planks with pegged joints, tall plain posts, woven fence, stone anchors, jars."""
import numpy as np, math, bpy
from util import *
L=7.3
def half_breadth(u): return 2.45*np.maximum(1-np.abs(u)**2.5,0)**.72
def sheer(u): return .92+.95*np.abs(u)**2.6+.25*np.abs(u)**8
def keel(u): a=np.abs(u); return -1.25+np.where(a>.55,((a-.55)/.45)**2.3*(1.55),0)
def section(u,v):
    """v 0..1 keel to sheer -> y,z"""
    b=half_breadth(u); k=keel(u); s=sheer(u); a=v*np.pi/2; n=1+.9*np.abs(u)**3; y=b*np.sin(a)**(.72*n)+.10*(1-v)**4+.055; z=k+(s-k)*(1-np.cos(a))**(.80+.1*np.abs(u)); return y,z
def surf(s_local,v): u=s_local/L; y,z=section(u,v); return y,z
def waterline_half(s): # half breadth at z=0
    u=np.clip(np.asarray(s,float)/L,-1,1); v=np.linspace(0,1,80); y,z=section(u[...,None],v); i=np.argmax(z>0,-1); return np.where(keel(u)<0,np.take_along_axis(y,i[...,None],-1)[...,0],0)
def wood(name,base=(.17,.098,.055),light=(.36,.245,.150),plank=True):
    t=mat(name); uv=t.uv(); x,y,_=t.sep(uv); z=t.sep(t.n('TexCoord',out=3))[2]
    if plank:
        STR=.235; r=t.m2('DIVIDE',y,STR); wob=t.mul(t.add(t.noise(t.xyz(x,0,0),.35,2),-.5),.5); r=t.add(r,wob); row=t.m2('FLOOR',r); fr=t.m2('SUBTRACT',r,row)
        shift=t.mul(t.white(t.xyz(row,3,0)),5.); PL=4.3; c=t.m2('DIVIDE',t.add(x,shift),PL); pl=t.m2('FLOOR',c); fc=t.m2('SUBTRACT',c,pl); rid=t.white(t.xyz(row,pl,1))
        d=t.m2('MINIMUM',fr,t.m2('SUBTRACT',1,fr)); seam=t.map(d,.012,.05); db=t.mul(t.m2('MINIMUM',fc,t.m2('SUBTRACT',1,fc)),PL/STR); butt=t.map(db,.012,.05); seam=t.m2('MINIMUM',seam,butt)
        # pegs: one row a little inside each plank edge, about every 21 cm, staggered by plank
        def pegs(yc,off):
            px=t.m2('DIVIDE',t.add(x,t.add(off,t.mul(rid,.2))),.21); jit=t.mul(t.add(t.white(t.xyz(t.m2('FLOOR',px),row,off)),-.5),.22); fx=t.m2('SUBTRACT',t.m2('FRACT',px),t.add(.5,jit)); dy=t.mul(t.m2('SUBTRACT',fr,yc),STR/.21); return t.map(t.m2('SQRT',t.add(t.mul(fx,fx),t.mul(dy,dy))),.045,.075,1,0)
        pg=t.m2('MAXIMUM',pegs(.17,0.0),pegs(.83,.1))
    else: rid=t.white(t.xyz(t.m2('FLOOR',t.mul(t.attr('part'),1)),0,0)); seam=1.; pg=0.
    gv=t.xyz(t.mul(x,.9),t.mul(y,13 if plank else 4),t.mul(rid,40)); g1=t.noise(gv,2.4,9,.62,.6); g2=t.noise(t.xyz(x,t.mul(y,3),0),1.1,5,.6); g3=t.noise(t.n('TexCoord',out=3),.55,4)
    col=t.mix(t.map(g1,.3,.72),base,light); col=t.mix(t.mul(t.map(g2,.42,.75),.55),col,(.40,.35,.29)); col=t.mix(t.mul(t.add(rid,-.5),.9),col,(.30,.17,.085)) if False else t.mix(.55,col,t.mix(rid,(.35,.33,.31),(1.75,1.58,1.36)),'MULTIPLY')
    col=t.mix(t.mul(t.map(g3,.45,.7),.5),col,(.05,.035,.025)); col=t.mix(t.m2('SUBTRACT',1,seam) if plank else 0.,col,(.012,.008,.006)); col=t.mix(t.mul(pg,.75) if plank else 0.,col,(.33,.24,.15))
    stk=t.noise(t.xyz(t.mul(x,3.2),t.mul(y,.35),7),1.6,7,.66); col=t.mix(t.mul(t.map(stk,.52,.74),.62),col,(.030,.020,.014)); col=t.mix(t.mul(t.map(stk,.46,.30),.35),col,(.46,.42,.36)); chip=t.map(t.noise(t.xyz(t.mul(x,2.),t.mul(y,6.),3),4.5,6,.7),.62,.70); col=t.mix(t.mul(chip,.55),col,(.42,.30,.19))   # tar runs, salt streaks, chips
    wetz=t.add(z,t.mul(t.add(t.noise(t.n('TexCoord',out=3),.8,5),-.5),.55)); wet=t.map(wetz,.30,.62,1,0) if plank else 0.
    salt=t.mul(t.map(wetz,.52,.66,0,1),t.map(wetz,.72,1.1,1,0)) if plank else 0.
    col=t.mix(t.mul(salt,.35) if plank else 0.,col,(.42,.38,.33)); col=t.mix(wet,col,t.mix(1.,col,(.50,.47,.45),'MULTIPLY'))
    ro=t.map(g1,.2,.8,.62,.9); ro=t.n('Mix',{0:wet,2:ro,3:.16}) if plank else ro
    h=t.add(t.add(t.mul(g1,.25),t.add(t.mul(rid,1.1),t.mul(chip,-.5))),t.add(t.mul(seam,1.),t.mul(pg,.25))) if plank else g1
    nb=t.bump(h,.016 if plank else .006,.9); return t.end(t.n('BsdfPrincipled',{'Base Color':col,'Roughness':ro,'Normal':nb,'Specular IOR Level':.4}))
def plain(name,c1,c2,scale,rough=.9,dist=.01,stretch=(1,1,1)):
    t=mat(name); p=t.n('Mapping',{'Vector':t.n('TexCoord',out=3),'Scale':stretch}); g=t.noise(p,scale,9,.6); return t.end(t.n('BsdfPrincipled',{'Base Color':t.mix(t.map(g,.3,.7),c1,c2),'Roughness':rough,'Normal':t.bump(g,dist,.8)}))
def build(ship):
    W=wood('planks'); S=wood('spar',(.12,.07,.038),(.30,.20,.12),plank=False); R=np.random.default_rng(5); out={}
    nu,nv=420,44; u=np.sin(np.linspace(-np.pi/2,np.pi/2,nu))*.5+np.linspace(-1,1,nu)*.5; v=np.linspace(0,1,nv); U,Vv=np.meshgrid(u,v,indexing='ij'); y,z=section(U,Vv)
    for sd in(1,-1):
        P=np.stack([U*L,y*sd,z],-1); gir=np.concatenate([np.zeros((nu,1)),np.cumsum(np.linalg.norm(np.diff(P,axis=1),axis=-1),1)],1); m=gir[nu//2]; uv=np.stack([U*L,np.broadcast_to(m[None],gir.shape)*.55+gir*.45],-1)
        obj(f'hull{sd}',P.reshape(-1,3),gridfaces(nu,nv,flip=sd<0),W,ship,uv.reshape(-1,2))
        Pi=P.copy(); Pi[...,1]-=sd*.07; obj(f'inner{sd}',Pi.reshape(-1,3),gridfaces(nu,nv,flip=sd>0),W,ship,uv.reshape(-1,2))
    parts=[]
    # cap rail, a lower wale, posts, deck beams through the side
    for sd in(1,-1):
        us=np.linspace(-1.,1.,160); yy,zz=section(us,1.); parts.append(tube(np.c_[us*L*1.01,sd*(yy-.02),zz+.03+.012*np.sin(us*9+sd)],.075,10,flat=1.3))
        yy,zz=section(us,.80); parts.append(tube(np.c_[us*L,sd*(yy+.02),zz],.055,8))
        for k in(-.70,-.53,-.37,-.18,-.02,.13,.33,.50,.66): j=R.normal(size=3); yy,zz=section(k,.885+.006*j[0]); parts.append(tube([[k*L,sd*(yy-.1),zz],[k*L+.02*j[1],sd*(yy+.11+.03*j[2]),zz-.012]],.080+.010*j[1],9))
    for sg,top,lean in((1,4.05,.42),(-1,3.75,.30)):
        q=np.linspace(0,1,40); zz=-.95+(top+.95)*q; ku=L*(.55+.45*np.clip((zz+1.25)/1.55,1e-3,1)**(1/2.3)); xx=sg*(ku+.02+.06*np.clip((zz-.3)/1.5,0,1)+lean*np.clip((zz-1.2)/3,0,1)**1.6); parts.append(tube(np.c_[xx,0*q,zz],np.interp(q,[0,.4,.93,1],[.17,.165,.125,.10]),12,flat=1.25))
    ks=np.linspace(-.80,.80,60); parts.append(tube(np.c_[ks*L,0*ks,keel(ks)-.03],.13,10,flat=1.2))
    v_,f_,uv_,s_=merge(parts); obj('timber',v_,f_,S,ship,uv_,attrs={'part':s_})
    # deck and hatch, so nothing is hollow
    us=np.linspace(-.93,.93,80); yy,_=section(us,.86); zz=section(us,.86)[1]-.05; w=np.linspace(-1,1,14); P=np.stack([np.broadcast_to(us[:,None]*L,(80,14)),yy[:,None]*w[None]*.98,np.broadcast_to(zz[:,None],(80,14))],-1); obj('deck',P.reshape(-1,3),gridfaces(80,14),S,ship,P.reshape(-1,3)[:,:2],attrs={'part':np.zeros(80*14)})
    # woven fence: stakes and wands
    wm=plain('wattle',(.055,.034,.018),(.19,.125,.068),3.,stretch=(1,1,6)); parts=[]
    for sd in(1,-1):
        st=np.arange(-.80,.801,.0315); 
        for i,k in enumerate(st): y0,z0=section(k,1.); h=.60+R.normal()*.035; tl=R.normal(size=2)*.012; parts.append(tube([[k*L,sd*(y0-.02),z0],[k*L+tl[0],sd*(y0+.02)+tl[1],z0+h]],[.020,.015],6))
        ks=np.linspace(-.805,.805,len(st)*4)
        for r in range(15):
            y0,z0=section(ks,1.); ph=(r%2)*np.pi; a=np.pi*(ks+.80)/.0315+ph; parts.append(tube(np.c_[ks*L,sd*(y0+.0+.024*np.cos(a)+.001*r),z0+.075+r*.034+.006*np.sin(ks*31+r*2.1)+.004*R.normal(size=len(ks))],.0155+.003*R.random(),5))
    v_,f_,uv_,s_=merge(parts); obj('fence',v_,f_,wm,ship,uv_)
    # stone anchors on the bow, storage jars amidships
    stone=plain('stone',(.12,.105,.085),(.30,.27,.22),5.,dist=.02); parts=[]
    for (x,yv,z0,ry,rz) in((5.55,.55,1.35,.35,.2),(5.35,-.50,1.33,.3,-.3),(4.95,.75,1.2,.4,.4)):
        a=np.linspace(0,2*np.pi,28,endpoint=False); rad=np.maximum(np.abs(np.cos(a))/.30,np.abs(np.sin(a))/.40)**-1; prof=[(0,-.08),(.8,-.10),(1,-.06),(1,.06),(.8,.10),(0,.08)]; P=np.array([[ [rad[i]*s_*np.cos(a[i])*(1-.18*np.sin(a[i])),d,rad[i]*s_*np.sin(a[i])] for i in range(28)] for s_,d in prof]); M=np.array(Matrix.Rotation(rz,3,'Z')@Matrix.Rotation(ry,3,'X')); P=P@M.T+[x,yv,z0]; parts.append((P.reshape(-1,3),gridfaces(6,28,wrap=True),P.reshape(-1,3)[:,:2]))
    v_,f_,uv_,_=merge(parts); obj('anchors',v_,f_,stone,ship,uv_)
    clay=plain('clay',(.20,.095,.05),(.36,.20,.115),3.5,rough=.8); parts=[]
    pr=np.array([(0,.02),(.10,.0),(.22,.18),(.30,.45),(.31,.62),(.25,.82),(.12,.93),(.10,1.02),(.145,1.07),(.12,1.08),(.09,1.0)]); q=np.linspace(0,1,40); pq=np.c_[np.interp(q,np.linspace(0,1,len(pr)),pr[:,0]),np.interp(q,np.linspace(0,1,len(pr)),pr[:,1])]
    for x,yv,s in((-2.1,.5,1.0),(-2.7,.95,.93),(-2.75,.1,1.05),(-3.35,.55,.98),(2.3,.7,.95),(2.9,.35,1.0),(2.55,-.35,.9),(3.4,-.1,.86)):
        a=np.linspace(0,2*np.pi,28,endpoint=False); P=np.stack([pq[:,None,0]*np.cos(a)*s+x,pq[:,None,0]*np.sin(a)*s+yv,np.broadcast_to(pq[:,None,1]*s+.62+.02*R.normal(),(40,28))],-1); parts.append((P.reshape(-1,3),gridfaces(40,28,wrap=True),P.reshape(-1,3)[:,:2]))
    v_,f_,uv_,_=merge(parts); obj('jars',v_,f_,clay,ship,uv_)
    return S
