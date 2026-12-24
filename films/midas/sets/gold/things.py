"""Geometry of the six things on the table. Everything in metres, table top at z=0."""
import bpy, numpy as np, math
from scipy.spatial import cKDTree
from util import *; import mats; from gold import Gild
PH=math.pi*(3-5**.5)
def place(v,at,yaw=0,tilt=None):
    v=np.asarray(v,float)
    if tilt is not None: v=v@tilt.T
    return v@rot((0,0,1),yaw).T+np.asarray(at,float)
CL=None          # (tree over the cloth, its heights), set by scene.py so small things lie on the folds
def seat(v,lift=.0002):
    """drop a finished piece onto the cloth"""
    if CL is None: return v
    c=v[:,:2].mean(0); d,i=CL[0].query(c); return v+[0,0,(CL[1][i] if d<.02 else 0)+lift-v[:,2].min()]
def reach(V,touch): return float(np.percentile(np.linalg.norm(V-np.asarray(touch),axis=1),99.6))*1.02
def smoothz(name,V,F,vox,it=5,fac=.5):
    """weld overlapping pieces into one skin"""
    o=obj(name,V,F); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox; s=o.modifiers.new('s','SMOOTH'); s.factor=fac; s.iterations=it; e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=bpy.data.meshes.new_from_object(e); bpy.data.objects.remove(o); n=len(me.vertices); v=np.empty(n*3,np.float32); me.vertices.foreach_get('co',v); f=np.empty(len(me.polygons)*4,np.int32); me.loops.foreach_get('vertex_index',f); bpy.data.meshes.remove(me); return v.reshape(-1,3),f.reshape(-1,4)
# ---------------------------------------------------------------- 1 cup
def cup(at,yaw,g,q=1.):
    out=[(0,.0),(.030,.0),(.0345,.0012),(.0350,.0040),(.0325,.0075),(.0235,.0115),(.0180,.0165),(.0185,.0205),(.028,.0255),(.0445,.0325),(.0560,.0430),(.0612,.0560),(.0618,.0700),(.0622,.0820),(.0648,.0925),(.0655,.0948)]
    inn=[(.0640,.0957),(.0618,.0935),(.0590,.0820),(.0585,.0700),(.0578,.0560),(.0525,.0455),(.0420,.0365),(.0260,.0300),(0,.0275)]
    A=bez([(r,z) for r,z in out],int(230*q)); B=bez([(r,z) for r,z in inn],int(170*q)); A[0,0]=B[-1,0]=1e-4; na=int(760*q); V,F=lathe(np.r_[A,B],na,.012,1); th=np.arctan2(V[:,1],V[:,0]); V[:,2]+=(.0007*np.sin(2*th+.6)+.0004*np.sin(5*th))*sst(V[:,2],.05,.095); isin=np.repeat(np.r_[np.zeros(len(A)),np.ones(len(B))],na)
    for an,wd,dp in((-1.18,.030,.0016),(-1.92,.017,.0010),(.55,.040,.0014),(2.4,.022,.0012)):          # a few old chips on the lip
        e=((th-an+np.pi)%(2*np.pi)-np.pi)/wd; V[:,2]-=dp*np.exp(-np.abs(e)**2.6)*sst(V[:,2],.0915,.0950)*(1+.3*np.sin(e*5))
    b=Bag(); b.add(V,F[:,::-1],inside=sst(isin,.4,.6),handle=0.)
    for s in(1,-1):
        nl=int(210*q); P=bez([(s*x,0,z) for x,z in((.0645,.0850),(.0740,.0985),(.0900,.1075),(.1015,.0950),(.1010,.0760),(.0880,.0600),(.0700,.0520),(.0590,.0462))],nl); t=np.linspace(0,1,nl); R=.0034+.0022*np.exp(-(t/.045)**2)+.0034*np.exp(-((1-t)/.055)**2)+.00022*noise3(P,70,30+s,2); v,f,_=tube(P,R,int(44*q),cap=False,flat=2.0); u0=v-np.repeat(P,int(44*q),0); v[:,1]+=.0009*np.sin(v[:,2]*60+s)+.0006*noise3(v,30,33); b.add(v,f,inside=0.,handle=1.)
    v,f=b.verts(),np.concatenate(b.F); ins,handle=(np.concatenate(b.A[k]) for k in('inside','handle')); v=v+np.c_[noise3(v,14,3),noise3(v,14,4),noise3(v,14,5)*.5]*.0008+np.c_[noise3(v,55,36),noise3(v,55,37),0*v[:,0]]*.00016
    w=place(v,at,yaw); touch=place([[.103,0,.092]],at,yaw)[0]; G=Gild('cup',touch,reach(w,touch)*1.10,g); o=obj('cup',w,f,mats.clay(G,at),attrs={'inside':ins,'handle':handle})
    zl=.0835; r=.0592; n,m=60,160; rr=np.linspace(0,1,n)**.7; a=np.linspace(0,2*np.pi,m,endpoint=False); R=rr[:,None]*r*(1+0*a); Z=zl+.0011*np.exp(-(1-rr[:,None])*r/.0011)+0*a; vv=np.stack([R*np.cos(a),R*np.sin(a),Z],-1).reshape(-1,3); obj('wine',place(vv,at,yaw),gridfaces(n,m,wrap=True,flip=True)[:,::-1],mats.wine(G,at,r))
    rng=np.random.default_rng(4); B=Bag()          # little bubbles caught at the edge
    for k in range(34):
        a=rng.normal(3.9,.55) if k<24 else rng.uniform(0,6.3); s=rng.uniform(.00035,.0011); R=r-.0010-s*.6-abs(rng.normal(0,.0016)); u,f2=ball(10,7); B.add(place(u*s+[R*math.cos(a),R*math.sin(a),zl+.0004+s*.12],at,yaw),f2)
    B.make('bubbles',mats.wine(G,at,r)); return G
def ball(n=24,m=14):
    t=np.linspace(.0001,np.pi-.0001,m); a=np.linspace(0,2*np.pi,n,endpoint=False); v=np.stack([np.sin(t)[:,None]*np.cos(a),np.sin(t)[:,None]*np.sin(a),np.broadcast_to(np.cos(t)[:,None],(m,n))],-1).reshape(-1,3); return v,gridfaces(m,n,wrap=True,flip=False)
# ---------------------------------------------------------------- 2 loaf
def pores(P,D,seed,rmin,rmax,dens,mask):
    """carve random round bubbles where mask; returns depth"""
    rng=np.random.default_rng(seed); lo,hi=P.min(0)-.004,P.max(0)+.004; n=int(np.prod(hi-lo)*dens); C=rng.uniform(lo,hi,(n,3)); R=rmin+(rmax-rmin)*rng.power(.20,n)*rng.uniform(.3,1,n); dep=np.zeros(len(P)); I=np.where(mask>.02)[0]; p=P[I]; Pw=p+np.c_[noise3(p,210,70,2),noise3(p,210,71,2),noise3(p,210,72,2)]*.0016; big=R>rmin+(rmax-rmin)*.25
    for sel,k in((big,5),(~big,4)):
        T=cKDTree(C[sel]); d,j=T.query(Pw,k=k); r=R[sel][j]; 
        # stretched bubbles: reuse distance only; the wall between two bubbles stays sharp
        x=np.sqrt(np.maximum(r*r-d*d,0)).max(1); dep[I]=np.maximum(dep[I],x)
    return dep*mask
def loaf(at,yaw,g,q=1.):
    n,m=int(620*q),int(1500*q); t=np.linspace(.0006,np.pi-.0006,n); a0=np.linspace(0,2*np.pi,m,endpoint=False); td=np.array([-.80,-.60,.12]); td/=np.linalg.norm(td); ac=math.atan2(td[1],td[0]); a=a0-.45*np.sin(a0-ac)            # more points on the torn side
    D=np.stack([np.sin(t)[:,None]*np.cos(a),np.sin(t)[:,None]*np.sin(a),np.broadcast_to(np.cos(t)[:,None],(n,m))],-1).reshape(-1,3); x,y,z=D.T
    R,H,B=.112,.070,.036; hh=np.where(z>0,H,.050); r=1/np.sqrt((x/R)**2+(y/R)**2+(z/hh)**2); r*=1+.045*noise3(D,1.3,1)+.022*noise3(D,3.1,2,3); fl=B*.98/np.maximum(-z,1e-3); r=-.006*np.log(np.exp(-np.minimum(r,.3)/.006)+np.exp(-np.minimum(fl,.4)/.006)); P=D*r[:,None]
    up=z.copy(); cut=np.zeros(len(P)); ear=np.zeros(len(P))
    for ang,off,wd,L in((.22,-.026,.0140,.098),(1.80,.012,.0130,.092)):          # two deep crossing slashes that opened in the oven
        c,s=math.cos(ang),math.sin(ang); l=P[:,0]*c+P[:,1]*s; e=-P[:,0]*s+P[:,1]*c-off-.006*np.sin(l*28+ang)-.0022*noise3(P,70,7,3); w=wd*np.sqrt(np.clip(1-(l/L)**2,0,1))+1e-5; k=e/w*(z>.05)+9*(z<=.05); val=np.clip(1-k*k,0,1)*(np.abs(k)<1); tex=1+.35*noise3(np.c_[l*3.0,e*1.,l*0],75,8,4); r=r-.0115*val**.6*np.minimum(w/wd,1)*tex; ear=np.maximum(ear,np.exp(-((np.abs(k)-1.10)/.16)**2)*np.minimum(w/wd,1)*np.where(k>0,1.,.55)); cut=np.maximum(cut,sst(1-np.abs(k),0,.12)*(w>.002))
    r=r+.0052*ear*(1+.4*noise3(D,14,9,3)); h=noise3(D,9,11,4,.6); r+=.0015*noise3(D,9,11,4,.36)+.00028*noise3(D,34,12,3)
    bl=noise3(D,22,13,2); r+=.0006*sst(bl,.25,.7)*(1-cut)                               # small blisters
    q0=D@td; pl=np.where(q0>.05,(.0900+.0055*noise3(D,2.2,14,2)+.0013*noise3(D,9,15,3))/np.maximum(q0,.05),9); P1=D*np.minimum(pl,r)[:,None]; crumb=sst(r-pl,-.0004,.0012); rc=np.minimum(r,pl)
    edge=np.exp(-((r-pl-.0012)/.0016)**2); dep=pores(P1,D,5,.0004,.0064,1.1e7,crumb); rc=rc-dep*.95-.00030*crumb*noise3(P1,420,16,3)+.0016*edge*noise3(D,30,17,3); P=D*rc[:,None]; hole=sst(dep,.0008,.0035)
    P[:,2]+=B; w=place(P,at,yaw); touch=place([[.088,-.052,.070]],at,yaw)[0]; G=Gild('loaf',touch,reach(w,touch),g); M=mats.bread(G); crumb*=1; f=gridfaces(n,m,wrap=True)
    obj('loaf',w,f,M,attrs={'cut':cut*(1-crumb),'crumb':crumb,'h':np.clip(.5+.5*h+.45*ear,0,1),'up':up,'hole':hole})
    # torn-off piece
    n,m=int(260*q),int(420*q); t=np.linspace(.001,np.pi-.001,n); a=np.linspace(0,2*np.pi,m,endpoint=False); D=np.stack([np.sin(t)[:,None]*np.cos(a),np.sin(t)[:,None]*np.sin(a),np.broadcast_to(np.cos(t)[:,None],(n,m))],-1).reshape(-1,3); r=1/np.sqrt((D[:,0]/.040)**2+(D[:,1]/.027)**2+(D[:,2]/.021)**2); r*=1+.22*noise3(D,1.6,21,2)+.035*noise3(D,5,22,3); cn=np.array([.35,.75,.55]); cn/=np.linalg.norm(cn); q0=D@cn; pl=np.where(q0>.05,.0175/np.maximum(q0,.05),9)*(1+.05*noise3(D,3,23,3)); cr=1-sst(r-pl,-.0004,.0010); rc=np.minimum(r,pl); P=D*rc[:,None]; dep=pores(P,D,6,.0004,.0056,1.1e7,cr); P=D*(rc-dep*.95-.0003*cr*noise3(P,420,24,3)+.0006*(1-cr)*noise3(D,16,25,3))[:,None]; P[:,2]-=P[:,2].min()+.001
    obj('chunk',seat(place(place(P,[-.135,-.085,.0],-.5),at,yaw),-.0008),gridfaces(n,m,wrap=True),M,attrs={'cut':0*cr,'crumb':cr,'h':.5+.4*noise3(D,6,26,3),'up':.4+0*cr,'hole':sst(dep,.0008,.003)})
    rng=np.random.default_rng(9); B2=Bag(); u,f=ball(16,11)
    for k in range(230):
        s=.0006+.0032*rng.power(.35)*rng.uniform(.4,1); e=rng.exponential(.045)+.004; th=rng.uniform(0,6.3); x,y=-.085+e*math.cos(th)*1.3,-.098+e*math.sin(th)*.75
        if math.hypot(x,y)<.104: continue
        v=u*s*[1,rng.uniform(.6,1),rng.uniform(.5,.85)]; v=v*(1+.38*noise3(u*.9+k*3.1,1.6,31,3))[:,None]; v=v@rot((rng.normal(),rng.normal(),rng.normal()),rng.uniform(0,6)).T; v[:,2]-=v[:,2].min(); B2.add(seat(place(v+[x,y,0],at,yaw),-.0001),f,crumb=float(rng.random()<.72),h=rng.uniform(.3,1),up=.0,cut=0,hole=rng.uniform(0,.4))
    B2.make('crumbs',M); return G
# ---------------------------------------------------------------- leaves
def leafgrid(L,W,seed,veins=7,serr=16,ser=.05,nu=90,nv=41,shape=(.85,1.25),fold=.18,curl=.25,twist=.0,wavy=.05):
    """leaf along +x from the origin, face up"""
    u=np.linspace(0,1,nu)[:,None]; v=np.linspace(-1,1,nv)[None]; w=(np.sin(np.pi*u**shape[0])**shape[1]*(1-.25*u)+.02*(1-u))*W/2; saw=(u*serr)%1; w=w*(1+ser*(saw**1.5-.4)*np.abs(v)**3); X=u*L+0*v; Y=w*v; X=X+np.abs(v)**2*w*.10
    mid=np.exp(-(v/.045)**2)*(1-.6*u); sv=(u*veins-np.abs(v)*1.15*(.5+.5*u)+.02*seed%1); side=np.exp(-((((sv+.5)%1)-.5)/.055)**2)*np.clip(1-np.abs(v)*.85,0,1)*.8; vein=np.maximum(mid,side)
    p=np.stack([X/L*3,Y/L*3,0*X+seed],-1).reshape(-1,3); Z=fold*np.abs(Y)-curl*L*(u**2)*.5+(wavy*L*noise3(p,1.5,41,2)).reshape(X.shape)*np.abs(v)**.7+.022*W*np.sin(((sv+.5)%1)*2*np.pi)*np.clip(1-np.abs(v),.1,1)-.012*W*mid
    if twist: a=twist*u; Y,Z=Y*np.cos(a)-Z*np.sin(a),Y*np.sin(a)+Z*np.cos(a)
    return np.stack([X,Y,Z],-1).reshape(-1,3),gridfaces(nu,nv,flip=True),dict(vein=vein.ravel(),across=np.broadcast_to(v,X.shape).ravel(),rim=np.maximum(np.abs(v),0*u+u**6).ravel())
def frame(d,up=(0,0,1)):
    d=np.asarray(d,float); d/=np.linalg.norm(d); y=np.cross(up,d); y/=np.linalg.norm(y)+1e-9; z=np.cross(d,y); return np.stack([d,y,z],1)
# ---------------------------------------------------------------- 3 grapes
def grapes(at,yaw,g,q=1.):
    rng=np.random.default_rng(11); n=112; R=rng.uniform(.0082,.0106,n)*1.0; s=rng.beta(1.15,1.5,n); env=lambda s:.046*(1-s)**.60*np.minimum(1,.55+s*3)+.004; ax=lambda s:np.stack([.085-.185*s,.012*np.sin(s*4),0*s+.030],-1)
    d=rng.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; P=ax(s)+d*env(s)[:,None]*rng.uniform(.6,1,(n,1))
    for it in range(420):
        A=ax(s); off=P-A; L=np.linalg.norm(off,axis=1); P-=off*np.clip((L-env(s)*.9)/np.maximum(L,1e-6),0,1)[:,None]*.10; P[:,2]-=.00035; P[:,2]=np.maximum(P[:,2],R*.96); D=P[:,None]-P[None]; dd=np.linalg.norm(D,axis=2)+np.eye(n); o=np.maximum((R[:,None]+R[None])*.985-dd,0)*(1-np.eye(n)); P+=(D/dd[...,None]*o[...,None]).sum(1)*.42; P[:,2]=np.maximum(P[:,2],R*.96)
    b=Bag(); st=Bag(); u,f=ball(int(56*q),int(38*q)); pole=(1-u[:,2])/2
    for i in range(n):
        A=ax(min(1,max(0,s[i]-.05))); o=P[i]-A; o=o/np.linalg.norm(o)+rng.normal(0,.22,3); o/=np.linalg.norm(o); M=np.stack([*np.linalg.svd(o[None])[2][1:],o],1); e=rng.uniform(1.03,1.16); v=u*[1,1,e]*(1+.018*noise3(u+i,1.2,43))[:,None]; v[:,2]+=.10*np.exp(-pole/.004)*0-(-1)*0; dent=.10*np.exp(-(1-pole)/.006)*0; stemend=1-pole; v=v*(1-.07*np.exp(-(pole)/.0*0-(1-pole)*0-(1-(1-pole))/.010)*0)[:,None] if 0 else v
        v=v*(1-.055*np.exp(-(1-pole)/.012))[:,None]; w=v@M.T*R[i]+P[i]; b.add(place(w,at,yaw),f,gid=rng.random(),pole=pole)
        a0=P[i]-o*R[i]*e*.93; tgt=ax(max(0,s[i]-.10)); mid=a0-o*.006; c=bez([a0,mid,mid*.45+tgt*.55+[0,0,-.001],tgt],12); vv,ff,_=tube(c,np.interp(np.linspace(0,1,12),[0,.12,.3,1],[.0019,.0013,.0009,.0011]),8,cap=False); st.add(place(vv,at,yaw),ff)
    sp=np.linspace(-.05,.9,40); c=ax(sp); vv,ff,_=tube(c,.0024-.0014*np.linspace(0,1,40),10,cap=False); st.add(place(vv,at,yaw),ff)
    c=bez([(.092,0,.026),(.112,.004,.034),(.134,.010,.030),(.150,.013,.022)],40); vv,ff,_=tube(c,.0024+.0008*noise3(c,120,44)+.0008*np.exp(-((np.linspace(0,1,40)-.45)/.06)**2),14,cap=False); st.add(place(vv,at,yaw),ff)
    c=bez([(.150,-.022,.0125),(.151,-.004,.017),(.150,.013,.022),(.149,.030,.026),(.151,.046,.0245)],50); vv,ff,_=tube(c,.0040+.0007*noise3(c,90,45,3),16,cap=False); vv=np.r_[vv,c[:1],c[-1:]]; k=len(vv); j=np.arange(16); ff=np.r_[ff,np.stack([np.full(16,k-2),(j+1)%16,j,j],-1),np.stack([np.full(16,k-1),k-18+j,k-18+(j+1)%16,k-18+(j+1)%16],-1)]; st.add(place(vv,at,yaw),ff)
    allv=b.verts(); touch=place([[.118,-.006,.040]],at,yaw)[0]; G=Gild('grapes',touch,reach(allv,touch)*.96,g); b.make('grapes',mats.grape(G)); st.make('grapestem',mats.woody(G,'gstem',(.26,.17,.06),(.36,.30,.10),.6))
    # vine leaf: five lobes, polar grid
    nr,na=int(110*q),int(420*q); rr=np.linspace(0,1,nr)[:,None]; th=np.linspace(-np.pi,np.pi,na,endpoint=False)[None]; lob=np.array([0,1.02,-1.02,2.02,-2.02]); ln=np.array([1.,.88,.86,.62,.60]); e=.40+0*th
    for l,k in zip(lob,ln): e=np.maximum(e,k*np.clip(np.cos((th-l)*1.25),0,1)**1.35)
    e=e*(1-.55*np.exp(-((np.abs(th)-np.pi)/.20)**2)); e=e*(1+.075*(np.abs(((th*9.5/np.pi*2)%1)-.5)*2-.5)+.03*np.sin(th*47)); L=.058; X,Y=rr*e*np.cos(th)*L,rr*e*np.sin(th)*L; vein=0*X; ph=np.arctan2(Y,X); rd=np.hypot(X,Y)
    for l,k in zip(lob,ln):
        al=rd*np.cos(ph-l); ac=np.abs(rd*np.sin(ph-l)); ok=al>0; vein=np.maximum(vein,ok*np.exp(-(ac/(.0007*(1.4-al/L/k)))**2)); sd=np.abs((((al-ac*.9)/.0088)%1)-.5); vein=np.maximum(vein,.65*ok*np.exp(-((.5-sd)*.0088/.00042)**2)*(ac<al*.62)*(ac>.0002))
    p=np.stack([X,Y,0*X],-1).reshape(-1,3); Z=(.010*noise3(p,28,46,2)).reshape(X.shape)*rr+.0014*np.cos(np.minimum(np.abs((ph[...,None]-lob)).min(-1),.5)*2*np.pi)*rr-.0007*vein+.18*np.abs(Y)*.5-6.5*(X-.01)**2*1.0-3*np.maximum(np.abs(Y)-.03,0)**1.5
    V=np.stack([X,Y,Z],-1).reshape(-1,3); T=rot((0,0,1),2.45)@rot((1,0,0),-.30)@rot((0,1,0),-.12); V=V@T.T+[.112,.010,.052]; lb=Bag(); lb.add(place(V,at,yaw),gridfaces(nr,na,wrap=True),vein=vein.ravel(),across=0*vein.ravel(),rim=np.broadcast_to(rr,X.shape).ravel()); lm=mats.leaf(G,'vineleaf',(.045,.095,.014),(.115,.185,.030),(.30,.32,.10),(.17,.22,.10),edge=(.24,.12,.035)); lb.make('vineleaf',lm)
    c=bez([(.112,.010,.052),(.118,.009,.049),(.126,.008,.040),(.130,.010,.032)],20); vv,ff,_=tube(c,.0011,8,cap=False); s2=Bag(); s2.add(place(vv,at,yaw),ff); s2.make('petiole',mats.woody(G,'petiole',(.34,.16,.07),(.28,.26,.08),.5)); return G
# ---------------------------------------------------------------- 4 rose
def rose(at,yaw,g,q=1.):
    rng=np.random.default_rng(5); N=64; b=Bag(); nu,nv=int(34*q),int(38*q); v=np.linspace(0,1,nu)[:,None]; u=np.linspace(-1,1,nv)[None]
    for i in range(N):
        t=(i+.5)/N; tt=t**.85; phi=i*PH+rng.normal(0,.22); Lh=.0165+.0215*tt+rng.normal(0,.0010); hw=(.0085+.0150*tt)*rng.uniform(.9,1.1); open_=np.radians(4+74*tt**1.7+rng.normal(0,4)); curl=np.radians(8+72*tt**1.4+rng.normal(0,9)); s=v
        ang=np.radians(62)*(1-tt)*np.exp(-s/.16)*0+open_*(.30+.70*s)+np.radians(38)*(tt+.10)*np.exp(-s/.22)*(1-s)-np.radians(34)*(1-tt)**.7*sst(s,.45,1)+curl*sst(s,.62,1.02)*tt
        ds=Lh/nu; r=.0012+.0052*tt**1.5+np.cumsum(np.sin(ang)*ds,0); z=np.cumsum(np.cos(ang)*ds,0)-.0035*tt
        w=hw*(np.sin(np.pi*np.clip(.10+.80*s,0,1))**.75*(.35+.95*s)); notch=.09*np.exp(-(u/.22)**2)*(rng.random()<.6)+.15*np.abs(u)**2.6; r=r+0*u; z=z+0*u; k=sst(s,.75,1.); r=r-notch*Lh*k*np.sin(ang)*1.0; z=z-notch*Lh*k*np.cos(ang)
        Rw=np.maximum(r*(1.0+.35*tt),.0045+.004*tt); a=u*w/Rw; edge=np.abs(u)**2.4; r2=Rw*np.cos(a)-(Rw-r); lat=Rw*np.sin(a); out=(.0024+.0030*tt)*edge*sst(s,.35,.95)*(rng.uniform(.3,1.4)); r2=r2+out
        X=r2*math.cos(phi)-lat*math.sin(phi); Y=r2*math.sin(phi)+lat*math.cos(phi); p=np.stack([X,Y,z],-1).reshape(-1,3); am=(.0006+.0014*tt+.0008*(1-tt))*(sst(s,.15,.9)+0*u).ravel()[:,None]; p=p+np.c_[noise3(p+i*.13,95,50+i%4,2),noise3(p+i*.17,95,54,2),noise3(p+i*.11,95,55,2)]*am
        b.add(p,gridfaces(nu,nv),across=(u+0*v).ravel(),along=(v+0*u).ravel(),ring=t,pid=rng.random())
    B0=b.verts(); st=Bag(); lb=Bag(); se=Bag()
    # hip, sepals and stem in the flower's own frame (z = flower axis)
    hp,hf=lathe([(1e-4,-.0165),(.0028,-.0160),(.0040,-.0125),(.0052,-.0085),(.0050,-.0045),(.0042,-.0015),(1e-4,-.0005)],28); st.add(hp,hf)
    for k in range(5):
        L,f,A=leafgrid(.026,.0072,60+k,veins=6,serr=5,ser=.10,nu=40,nv=13,shape=(.45,.9),fold=.25,curl=.9,wavy=.10); a=k*2*np.pi/5+.3; d=np.array([math.cos(a),math.sin(a),-.20]); se.add(L@frame(d).T+[.0042*math.cos(a),.0042*math.sin(a),-.0025],f,**A)
    tilt=frame([.80,-.10,.60]); # local x-> ... flower axis given below
    axis=np.array([-.46,-.62,.64]); axis/=np.linalg.norm(axis); zc=np.cross(axis,[0,0,1]); zc/=np.linalg.norm(zc); M=np.stack([zc,np.cross(axis,zc),axis],1); C=np.array([-.055,-.020,.0300])
    Pt=B0@M.T+C; C=C-[0,0,np.percentile(Pt[:,2],.4)-.0060]; Pt=B0@M.T+C; Pt[:,2]=np.where(Pt[:,2]<.0035,.0035+.15*(Pt[:,2]-.0035),Pt[:,2]); Pt[:,2]-=Pt[:,2].min(); hpw=lambda x:x@M.T+C
    j0=hpw(np.array([[0,0,-.0155]]))[0]; up_=lambda p,z:np.array([p[0],p[1],max(p[2],z)]); path=bez([j0,up_(j0-axis*.010,.0042),up_(j0-axis*.022+[.008,.006,-.001],.0048),[.030,.030,.0070],[.075,.028,.0060],[.125,.012,.0055],[.172,.000,.0048]],120); vv,ff,_=tube(path,np.interp(np.linspace(0,1,120),[0,.05,.2,1],[.0023,.0018,.0019,.0026]),14,cap=False); k=len(vv); vv=np.r_[vv,path[-1:]]; j=np.arange(14); ff=np.r_[ff,np.stack([np.full(14,k),k-14+j,k-14+(j+1)%14,k-14+(j+1)%14],-1)]
    stw=Bag(); stw.add(place(vv,at,yaw),ff); hq=hpw(hp); hq[:,2]=np.maximum(hq[:,2],.0004); stw.add(place(hq,at,yaw),hf)
    T=np.gradient(path,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]
    for i in(30,41,55,63,78,90,101,110):          # hooked thorns
        d=rng.normal(size=3); d-=T[i]*(d@T[i]); d[2]=abs(d[2]); d/=np.linalg.norm(d); h=rng.uniform(.0035,.0060); c=bez([path[i],path[i]+d*h*.6,path[i]+d*h-T[i]*(-h*.35)],8); c[:,2]=np.maximum(c[:,2],.001); a,f,_=tube(c,np.linspace(.0016,.00008,8),8,cap=False); stw.add(place(a,at,yaw),f)
    wl=Bag()
    for i,side,sz in((29,-1,.95),(50,1,1.1),(82,-1,1.)):          # compound leaves of five
        o=path[i]; d=np.array([.35,side*.85,.42]); d/=np.linalg.norm(d); rc=bez([o,o+d*.018,o+d*.040+[.006,0,-.002],o+d*.064+[.016,0,-.010]],40); a,f,_=tube(rc,np.linspace(.0011,.0005,40),7,cap=False); stw.add(place(a,at,yaw),f); tg=np.gradient(rc,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]
        for m,(ix,s2) in enumerate(((39,0),(27,1),(27,-1),(15,1),(15,-1))):
            t=tg[ix]; sd=np.cross([0,0,1],t); sd/=np.linalg.norm(sd); dd=t*(1 if s2==0 else .45)+sd*s2*1.0+[0,0,rng.uniform(-.15,.2)]; L=(.036 if s2==0 else (.031 if ix>20 else .026))*sz*rng.uniform(.92,1.08); V,f,A=leafgrid(L,L*.62,70+m+i,veins=8,serr=17,ser=.13,nu=int(90*q),nv=int(41*q),shape=(.72,.85),fold=.20,curl=.35,twist=rng.normal(0,.25),wavy=.07); V=V@frame(dd,(0,0,1)).T+rc[ix]+(dd/np.linalg.norm(dd))*.0015; V[:,2]=np.where(V[:,2]<.004,.004+.1*(V[:,2]-.004),V[:,2]); wl.add(place(V,at,yaw),f,**A)
    w=place(Pt,at,yaw); allv=np.r_[w,stw.verts()]; touch=place(hpw(np.array([[.024,-.018,.020]])),at,yaw)[0]; touch=place(np.array([[-.030,-.045,.060]]),at,yaw)[0]; G=Gild('rose',touch,float(np.linalg.norm(w-touch,axis=1).max())*1.02,g); b.V=[w.astype(np.float32)]; o=b.make('petals',mats.petal(G)); m=o.modifiers.new('t','SOLIDIFY'); m.thickness=.00022; m.offset=0; m.use_rim=True
    green=mats.leaf(G,'roseleaf',(.022,.060,.018),(.060,.120,.030),(.17,.22,.09),(.13,.19,.10),trans=.28,gloss=.40,edge=(.17,.06,.03)); wl.make('roseleaves',green); sv=hpw(se.verts()); sv[:,2]=np.where(sv[:,2]<.003,.003+.1*(sv[:,2]-.003),sv[:,2]); se.V=[place(sv,at,yaw)]; se.F=[np.concatenate(se.F)]; se.make('sepals',green); stw.make('rosestem',mats.woody(G,'rstem',(.085,.125,.035),(.17,.085,.045),.45,.3,.6)); 
    # one fallen petal
    lp=b.F[0]; k=nu*nv; pv=B0[(N-3)*k:(N-2)*k]; c0=pv.mean(0); pv=(pv-c0); U,S,Vt=np.linalg.svd(pv,full_matrices=False); pv=pv@Vt.T; pv=pv*[1,1,1.]; pv[:,2]*=np.sign(pv[:,2][0]-pv[:,2][k//2]+1e-9); pv[:,2]-=pv[:,2].min(); fb=Bag(); fb.add(seat(place(place(pv,[-.118,-.060,.0008],.8),at,yaw)),gridfaces(nu,nv),across=(u+0*v).ravel(),along=(v+0*u).ravel(),ring=.95,pid=.3); fo=fb.make('fallen',bpy.data.materials['petal']); m=fo.modifiers.new('t','SOLIDIFY'); m.thickness=.00022; m.offset=0; return G
# ---------------------------------------------------------------- 5 reed
def reed(at,yaw,g,q=1.):
    rng=np.random.default_rng(8); hj=.150; stems=[]; pl=Bag(); st=Bag(); lb=Bag(); touch=None
    def one(base,top,bend,Lp,seed,dens=1.,nleaf=4):
        rng=np.random.default_rng(seed); base,top=np.array(base,float),np.array(top,float); path=bez([base,base*.62+top*.38+np.array(bend)*.25,base*.28+top*.72+np.array(bend)*.12,top],160); t=np.linspace(0,1,160); T=np.gradient(path,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]
        nodes=[.16,.34,.52,.70,.86]; R=.0030-.0013*t+sum(.00055*np.exp(-((t-k)/.006)**2) for k in nodes); v,f,_=tube(path,R,12,cap=False); st.add(v,f,gid=0)
        for k,nd in enumerate(nodes[:nleaf]):          # leaf sheath hugging the stem, then a long arching blade
            i=int(nd*159); j=min(159,i+24); v,f,_=tube(path[i:j],np.linspace(.0036,.0030,j-i)*(1-.25*nd)+.0002,12,cap=False); st.add(v,f,gid=1); o=path[j-1]; a=k*np.pi+rng.normal(0,.35)+seed; h=np.array([math.cos(a),math.sin(a)*.55,0]); L=rng.uniform(.20,.31)*(1.1-.35*nd); W=rng.uniform(.013,.019); s=np.linspace(0,1,70); el=np.radians(68)-np.radians(rng.uniform(95,150))*s**1.3; ds=L/70; c=o+np.cumsum(np.cos(el)*ds)[:,None]*h/np.linalg.norm(h)+np.cumsum(np.sin(el)*ds)[:,None]*[0,0,1]; tt=np.gradient(c,axis=0); tt/=np.linalg.norm(tt,axis=1)[:,None]; sd=np.cross(tt,[0,0,1.]); sd/=np.linalg.norm(sd,axis=1)[:,None]; tw=rng.normal(0,1.0)*s; nn=np.cross(sd,tt); sd2=sd*np.cos(tw)[:,None]+nn*np.sin(tw)[:,None]; n2=np.cross(sd2,tt); vv=np.linspace(-1,1,17); w=W/2*np.minimum(1,(.35+s*4))*(1-s**2.2)**.8+.0003; fold=.34*np.abs(vv)*(1-.5*s[:,None]); V=c[:,None]+sd2[:,None]*(w[:,None]*vv)[...,None]+n2[:,None]*(w[:,None]*fold)[...,None]; vein=np.maximum(np.exp(-(vv/.06)**2),.55*np.exp(-((((vv*4.5)%1)-.5)/.16)**2))+0*s[:,None]; lb.add(V.reshape(-1,3),gridfaces(70,17),vein=vein.ravel(),across=np.broadcast_to(vv,(70,17)).ravel(),rim=np.maximum(np.abs(vv),s[:,None]**3).ravel())
        # plume: whorls of drooping branches, each with twigs, each twig with silky spikelets
        i0=int(159*(1-Lp/np.linalg.norm(top-base))); side=np.array([.80,-.15,0]); npt=int(104*dens)
        G1=[];
        for b in range(npt):
            s=(b/npt)**.9; i=int(i0+(159-i0)*s); o=path[i]; a=b*PH+rng.normal(0,.3); h=np.array([math.cos(a),math.sin(a),0])+side*.55; h/=np.linalg.norm(h); L=(.105*(1-s)**.62*(.45+.55*min(1,s*4+.3))+.018)*rng.uniform(.75,1.15); m=16; x=np.linspace(0,1,m); el=np.radians(rng.uniform(52,74))-np.radians(rng.uniform(45,95))*x**1.4; ds=L/m; c=o+np.cumsum(np.cos(el)*ds)[:,None]*h+np.cumsum(np.sin(el)*ds)[:,None]*[0,0,1]; v,f,_=tube(c,np.linspace(.00042,.00014,m),4,cap=False); pl.add(v,f,pid=rng.random(),hair=0)
            for w in range(int(L/.0036)):
                k=min(m-2,int((.12+.86*rng.random())*m)); G1.append((c[k]*(1-(r:=rng.random()))+c[k+1]*r,c[k+1]-c[k]))
        K=len(G1); O=np.array([x[0] for x in G1]); D=np.array([x[1] for x in G1]); D/=np.linalg.norm(D,axis=1)[:,None]; per=3; O=np.repeat(O,per,0); D=np.repeat(D,per,0); D=D+rng.normal(0,.42,D.shape)+[0,0,-.18]; D/=np.linalg.norm(D,axis=1)[:,None]; O=O+D*rng.uniform(.001,.009,(len(O),1)); S=np.cross(D,rng.normal(size=D.shape)); S/=np.linalg.norm(S,axis=1)[:,None]; U=np.cross(D,S); M=len(O); L=rng.uniform(.0065,.0110,(M,1)); pid=rng.random(M)
        for gl in range(4):          # glumes: slim pointed scales, each a 2x3 folded strip
            sp=(gl-1.5)*.16; dd=D+S*sp+U*rng.normal(0,.06,(M,1)); st0=O+D*L*.12*gl; ll=L*(.62-.05*gl); ww=.00042; pts=np.stack([st0,st0+dd*ll*.38+U*ww+S*.00012,st0+dd*ll*.38-U*ww+S*.00012,st0+dd*ll*.72+U*ww*.6,st0+dd*ll*.72-U*ww*.6,st0+dd*ll],1); F=(np.array([[0,1,2,2],[1,3,4,2],[3,5,4,4]])[None]+np.arange(M)[:,None,None]*6).reshape(-1,4); pl.add(pts.reshape(-1,3),F,pid=np.repeat(pid,6),hair=0)
        nh=int(11*q); I=np.repeat(np.arange(M),nh); dh=D[I]+rng.normal(0,.30,(M*nh,3)); dh/=np.linalg.norm(dh,axis=1)[:,None]; o=O[I]+D[I]*L[I]*rng.uniform(.05,.35,(M*nh,1)); lh=L[I]*rng.uniform(.6,1.15,(M*nh,1)); sd=np.cross(dh,rng.normal(size=dh.shape)); sd/=np.linalg.norm(sd,axis=1)[:,None]; ww=.00006; mid=o+dh*lh*.55+rng.normal(0,.0003,o.shape); pts=np.stack([o-sd*ww,o+sd*ww,mid+sd*ww,mid-sd*ww,o+dh*lh+[0,0,-.0004]],1); F=(np.array([[0,1,2,3],[3,2,4,4]])[None]+np.arange(M*nh)[:,None,None]*5).reshape(-1,4); pl.add(pts.reshape(-1,3),F,pid=np.repeat(pid[I],5),hair=1)
        return path
    p1=one((.012,.0,.03),(-.055,-.012,.590),(-.02,0,0),.215,1); p2=one((-.012,.012,.03),(.085,.035,.500),(.02,.01,0),.170,2,.72,3)
    for B in(pl,st,lb): B.V=[place(np.concatenate(B.V),at,yaw).astype(np.float32)]; B.F=[np.concatenate(B.F)]
    allv=np.r_[pl.verts(),lb.verts()]; touch=place(np.array([[.075,-.02,.400]]),at,yaw)[0]; G=Gild('reed',touch,reach(allv,touch)*1.10,g); pl.make('plume',mats.plume(G)); st.make('reedstem',mats.woody(G,'reedstem',(.33,.27,.10),(.46,.37,.17),.42,.15,.5)); lb.make('reedleaves',mats.leaf(G,'reedleaf',(.10,.135,.035),(.23,.24,.075),(.36,.34,.14),(.24,.26,.12),trans=.45,gloss=.5,edge=(.42,.29,.12)))
    # plain clay jar that holds them; it stays clay
    J=Gild('jar',touch,1,0); prof=[(1e-4,0),(.030,0),(.0335,.002),(.0345,.006),(.043,.030),(.0525,.062),(.0515,.088),(.040,.112),(.0285,.128),(.0265,.138),(.0300,.147),(.0325,.1495),(.0305,.151),(.0265,.147),(.0230,.137),(.0245,.126),(.034,.108),(.030,.06),(1e-4,.05)]; v,f=lathe(bez(prof,150),160,.02,3); v+=np.c_[noise3(v,12,60),noise3(v,12,61),0*v[:,0]]*.0010; n=mats.woody(J,'jar',(.36,.185,.090),(.52,.31,.17),.62,.5,.45); obj('jar',place(v,at,yaw),f[:,::-1],n); return G,J
# ---------------------------------------------------------------- 6 coin, lump, flakes
def coin(at,yaw,g,q=1.):
    rng=np.random.default_rng(3); allv=[]; discs=[]
    def disc(R,T,seed):
        nr,na=int(90*q),int(360*q); prof=bez([(1e-5,-T/2),(R*.5,-T/2),(R*.90,-T/2*.92),(R*.985,-T*.22),(R,.0),(R*.985,T*.22),(R*.90,T/2*.92),(R*.5,T/2),(1e-5,T/2)],nr*2); v,f=lathe(prof,na); a=np.arctan2(v[:,1],v[:,0]); r=np.hypot(v[:,0],v[:,1])/R; c=np.c_[np.cos(a),np.sin(a),0*a+seed]; k=1+.045*noise3(c,1.1,seed,2)*r+.012*noise3(c,5,seed+1,3)*r
        for j in range(rng.integers(2,5)): x=rng.uniform(-3.1,3.1); k=k-.05*rng.uniform(.4,1)*np.exp(-(((a-x+np.pi)%(2*np.pi)-np.pi)/.018)**2)*sst(r,.82,1)          # little splits in the rim
        v[:,:2]*=k[:,None]; dome=.0016*(1-r**2)*(R/.016); hm=0
        C=rng.uniform(-R,R,(46,2)); d,_=cKDTree(C).query(v[:,:2]); hm=.00026*np.minimum(d/.003,1.5)**2; v[:,2]+=dome*.35+np.sign(v[:,2])*hm*(r<.97)+.0005*noise3(v,70,seed+2,2); return v,f
    specs=[((-.004,-.013,.0),57,0,.0185,.0027),((.0310,-.0120,.0),0,1.1,.0165,.0025),((.0440,.0040,.0),7,2.2,.0160,.0025),((-.0400,-.0060,.0),0,.4,.0150,.0023)]
    b=Bag()
    for i,(o,tl,yw,R,T) in enumerate(specs):          # one leans on the lump and faces us, one rides on its neighbour
        v,f=disc(R,T,80+i*3); v=v@rot((0,0,1),yw).T
        if tl==57: v=v@(rot((0,0,1),-.16)@rot((1,0,0),math.radians(tl))).T
        elif tl: v=v@rot((0,1,0),math.radians(tl)).T@rot((0,0,1),.75).T
        v[:,2]-=v[:,2].min()
        if tl==57: v[:,1]-=v[v[:,2]<.0015,1].mean()
        v+=o; b.add(place(v,at,yaw),f[:,::-1])
    # bun-shaped lump, cast in a hollow and beaten
    u,f=ball(int(300*q),int(190*q)); v=u*[.0300,.0190,.0185]; v[:,2]=np.where(v[:,2]<0,v[:,2]*.75,v[:,2]); v*=(1+.13*noise3(u,1.2,90,2)+.045*noise3(u,3.2,91,3))[:,None]; C=rng.normal(size=(70,3)); C/=np.linalg.norm(C,axis=1)[:,None]; d,_=cKDTree(C).query(u); v+=u*(.0011*np.minimum(d/.25,1.4)**2)[:,None]+u*(.00025*noise3(u,16,92,3))[:,None]; v=v@rot((0,0,1),-.15).T; v[:,2]-=v[:,2].min()+.0008; v+=[.002,.0250,0]; lv=place(v,at,yaw); lb=Bag(); lb.add(lv,f)
    fl=Bag()
    for k in range(64):
        m=11; s=.0008+.0042*rng.power(.45); th=np.linspace(0,2*np.pi,22,endpoint=False); rr=np.linspace(0,1,6)[:,None]; e=(1+.45*noise3(np.c_[np.cos(th),np.sin(th),0*th+k],1.3,93,3)); X=rr*e*np.cos(th)*s*1.3; Y=rr*e*np.sin(th)*s*.8; Z=.30*s*noise3(np.c_[X.ravel(),Y.ravel(),0*X.ravel()+k]/s,.8,94,3).reshape(X.shape)+rng.uniform(-.25,.5)*X**2/s; v=np.stack([X,Y,Z],-1).reshape(-1,3)@rot((rng.normal(),rng.normal(),0),rng.uniform(0,.35)).T@rot((0,0,1),rng.uniform(0,6.3)).T; v[:,2]-=v[:,2].min()-.0002; e=rng.exponential(.017)+.003; a=rng.uniform(0,6.3); o=np.array([.010+e*math.cos(a)*1.9,-.034+e*math.sin(a)*.55,0]); 
        if o[1]>-.012: continue
        fl.add(seat(place(v+o,at,yaw)),gridfaces(6,22,wrap=True))
    V=np.r_[b.verts(),lb.verts(),fl.verts()]; touch=place([[.040,.004,.024]],at,yaw)[0]; G=Gild('coin',touch,reach(V,touch)*.88,g); b.make('discs',mats.bronze(G)); lb.make('lump',mats.stone(G)); o=fl.make('flakes',mats.stone(G) if 0 else mats.woody(G,'flake',(.22,.12,.05),(.42,.28,.14),.75,.2,1.5)); m=o.modifiers.new('t','SOLIDIFY'); m.thickness=.00018; return G
