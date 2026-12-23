"""One function per camera. Each builds its place from nothing and returns nothing; O holds options."""
import numpy as np, math, bpy
from mathutils import Vector
from util import *; from plants import *; from ground import *; import sky; from water import watermat
def cam(loc,yaw,pitch,lens,focus,f=8.,roll=0.):
    sc=bpy.context.scene; cd=bpy.data.cameras.new('cam'); o=bpy.data.objects.new('cam',cd); sc.collection.objects.link(o); sc.camera=o; cd.lens=lens; cd.sensor_width=36; cd.clip_end=60000; cd.clip_start=.02; o.location=loc; o.rotation_mode='YXZ'
    from mathutils import Euler
    o.rotation_mode='XYZ'; o.rotation_euler=(Euler((math.radians(90+pitch),0,math.radians(-yaw)),'XYZ').to_matrix()@Euler((0,0,math.radians(roll)),'XYZ').to_matrix()).to_euler(); cd.dof.use_dof=True; cd.dof.focus_distance=focus; cd.dof.aperture_fstop=f; cd.dof.aperture_blades=9; return o
def haze(S,D,col,glow,pw=8.,h=1e9,k=1.): HAZE.update(on=True,D=D,col=col,glow=glow,sun=S,pw=pw,h=h,k=k)
def inwedge(x,y,c,yaw,half,r0=0.): a=np.degrees(np.arctan2(x-c[0],y-c[1]))-yaw; return (np.abs(a)<half)&(np.hypot(x-c[0],y-c[1])>r0)
G1=((.075,.125,.022),(.125,.185,.035)); STR=((.42,.32,.15),(.55,.43,.22))
def grassmat(name='grass',dry=(.25,.75),g=G1,d=STR): return leafmat(name,*g,*d,dry=dry,tr=.45,gloss=.05)
def yaws(r,n,tilt=.12): return tilt_rot(r.uniform(0,6.283,n),np.abs(r.normal(0,tilt,n)),r.uniform(0,6.283,n))
def reedset(t,wind,nshape,nphase,lod=1.,seed0=0,plume=lambda i:i%5!=4):
    m=bpy.data.materials.get('reed') or reedmat(); mk=lambda i,j,t:reed(seed0+i,m,t,phase=2*math.pi*j/nphase,wind=wind,plume=plume(i),lod=lod); R=[[mk(i,j,t) for j in range(nphase)] for i in range(nshape)]
    def move(t):
        for i in range(nshape):
            for j in range(nphase): n=mk(i,j,t); old=R[i][j].data; R[i][j].data=n.data; bpy.data.objects.remove(n); bpy.data.meshes.remove(old)
    ANIM.append(move); return R
def grassset(t,specs):
    """tufts that move with the wind; specs = keyword sets for tuft()"""
    T=[tuft(t=t,**k) for k in specs]
    def move(t):
        for o,k in zip(T,specs): n=tuft(t=t,**k); old=o.data; o.data=n.data; bpy.data.objects.remove(n); bpy.data.meshes.remove(old)
    ANIM.append(move); return T
def plantreeds(name,R,P,r,t,wind,windaz,scale=(.8,1.12),lean=.05):
    """phase runs downwind so gusts travel through the bed"""
    n=len(P); ns,npz=len(R),len(R[0]); w=np.array([math.cos(windaz),math.sin(windaz)]); ph=(-(P[:,0]*w[0]+P[:,1]*w[1])*1.15+r.normal(0,.55,n)); j=np.round(ph/(2*math.pi)*npz).astype(int)%npz; i=r.integers(0,ns,n); tl=np.clip(np.abs(r.normal(0,lean,n)),0,.3); a=r.uniform(0,6.283,n); yaw=windaz+r.normal(0,.42,n)
    def rot(t): gust=.5+.5*np.sin(.75*t-(P[:,0]*w[0]+P[:,1]*w[1])*.42+.8*pn(P[:,0]*.3,P[:,1]*.3,t*.2)); lx=tl*np.cos(a)+.085*wind*gust*w[0]; ly=tl*np.sin(a)+.085*wind*gust*w[1]; return tilt_rot(yaw,np.hypot(lx,ly),np.arctan2(ly,lx))
    made=scatter(name,[x for k in R for x in k],P,rot(t),r.uniform(*scale,n),pick=i*npz+j)
    def move(t):
        q=rot(t)
        for o,m in made: o.data.attributes['rot'].data.foreach_set('vector',q[m].astype(np.float32).ravel()); o.data.update()
    ANIM.append(move)
# ============================================================ the bank: "reeds" and "hole"
def shore(x): return 7.7-1.9*ss(-x,.2,4.5)+.35*np.sin(x*.8+1.)+.30*pn(x*1.1,0,0,3)+.10*pn(x*4,0,0,4)
def farshore(x): return 31+2.5*np.sin(x*.07+2.)+1.2*pn(x*.2,3.,0,5)
def bank_h(x,y):
    d=shore(x)-y; d2=y-farshore(x); b=.02*pn(x*1.7,y*1.7,0,6)+.007*fbm(x*7,y*7,0,3,seed=7); near=np.where(d>0,.33*(1-np.exp(-np.maximum(d,0)/.55))+.02*np.maximum(d,0)+b,-.85*(1-np.exp(np.minimum(d,0)/1.6))+b*.5)
    f=np.where(d2>0,.75*(1-np.exp(-np.maximum(d2,0)/.7))+.012*np.maximum(d2,0)+.25*fbm(x*.09,y*.09,0,4,seed=8)*ss(d2,0,6),-.85*(1-np.exp(np.minimum(d2,0)/2.))); z=np.where(y<19,near,f); r=np.hypot(x,y); hh=ss(d2+18*fbm(x/90,y/90,0,3,seed=9),26,360); z=z+hh*(34+22*np.sin(x/140+.6)+20*ss(x,20,190)+13*fbm(x/70,y/70,0,5,seed=10)+(3.5*np.clip(fbm(x/22,y/22,0,4,seed=12),-1,9)))
    return z+ss(y,900,5200)*(330+75*fbm(x/2600,y/2600,0,4,.34,seed=11)+130*fbm(x/3100,y/3100,0,2,seed=13))
def bare_a(x,y,z): return np.clip(ss(.9*pn(x*.7,y*.7,0,14)+.45*pn(x*2.6,y*2.6,0,15)+1.15-np.abs(x+.9-.10*y)/3.1-.1*np.maximum(y-5,0),.05,.65),0,1)*(y<12)
def bank(O,hole=False,stage=None):
    t=float(O.get('t',0)); wind=float(O.get('wind',1)); r=np.random.default_rng(int(O.get('seed',3))); C=(.15,-1.7,1.32) if not hole else (.22,.35,1.05+.33)
    el,az=(13.,-5.) if not hole else (17.,-24.) if not stage else (27.,-38.); S=sky.world(el,az,strength=.11,sun=13. if not hole else 8.,suncol=(1,.70,.40) if not stage else (1,.86,.64),aerosol=1.7,cloud=.8,cth=.53,lit=(17,10.5,6.2),shade=(4.2,3.8,4.3),glow=.85,glowcol=(1,.66,.34),fill=2.2,seed=2.3)
    haze(S,950.,(.46,.42,.40),(2.3,1.30,.60),pw=9,h=100.)
    if not hole: cam(C,0.7,4.2,38,8.4,2.8)
    else: cam(C,-4.5,-14.5,45,2.95,4.)
    E=earthmat(name='earth',far=True); fan(bank_h,E,C,0,66 if not hole else 62,r0=.9,R=9000,h=1.35,na=900,attrs=dict(bare=bare_a if not hole else lambda x,y,z:np.maximum(bare_a(x,y,z),ss(np.hypot(x-HOLE[0],y-HOLE[1]),1.6,1.0)),wet=lambda x,y,z:ss(z,.17,.03),gravel=lambda x,y,z:np.clip(ss(z,.12,-.05)*ss(pn(x*.5,y*.5,0,16),-.2,.3)+(z<-.1),0,1),rocky=lambda x,y,z:.7*ss(fbm(x/16,y/16,0,5,seed=17),.50,.95)*(y>50)))
    fan(lambda x,y:0*x,watermat(t,rip=1.15,flow=(1,.12,0),deep=(.020,.026,.014),clear=2.2),C,0,70,r0=3.,R=60,h=1.35,na=500,k=.004,kmax=.02,attrs=dict(depth=lambda x,y,z:-bank_h(x,y),calm=lambda x,y,z:.75*ss(np.abs(y-shore(x)),1.6,.2)),name='water')
    # reeds
    wa=math.radians(float(O.get('windaz',8)))   # wind blows to screen right
    R=reedset(t,wind,int(O.get('shapes',11)),4)
    def bed(n,x0,x1,a,b,edge=.8):
        x=r.uniform(x0,x1,n); y=shore(x)+r.uniform(a,b,n); k=.40+1.15*pn(x*1.15,y*1.4,0,21)-1.2*ss(x,x0+edge,x0)+.25*ss(x,2.4,.2)-.9*ss(y-shore(x),a+.7,a)-.6*ss(y-shore(x),b-.6,b); m=r.random(n)<k; x,y=x[m],y[m]; return np.stack([x,y,bank_h(x,y)-.02],-1)
    if not hole:
        P=np.concatenate([bed(4300,-.6,8.2,-1.25,1.35),bed(1500,-9.5,-4.6,-.8,2.4)]); plantreeds('bed',R,P,r,t,wind,wa,scale=(.72,1.16),lean=.07); print('reeds',len(P))
        Y=reedset(t,wind,4,2,lod=.2,seed0=60,plume=lambda i:False); P=bed(1700,-1.1,8,-1.6,.9); plantreeds('young',Y,P,r,t,wind,wa,scale=(.28,.62),lean=.12)
    else:
        P=bed(1100,-9.5,-5.2,.2,2.6); plantreeds('bed',R,P,r,t,wind,wa); P=bed(700,3.4,8,-.6,2.2); plantreeds('bed2',R,P,r,t,wind,wa)
    n=5200; x=r.uniform(-34,34,n); y=farshore(x)+r.uniform(-1.6,2.2,n); m=pn(x*.16,y*.3,0,23)>-.12; x,y=x[m],y[m]; plantreeds('farbed',R,np.stack([x,y,bank_h(x,y)],-1),r,t,wind,wa)
    # grass and weeds on the near bank
    gm=grassmat() if not stage else grassmat(dry=(.55,1.25),g=((.080,.150,.022),(.135,.215,.038))); T=grassset(t,[dict(seed=100+i,mat=gm,n=90,h=[.16,.26,.38,.48][i%4],spread=.06,ears=.25*(i%2),wind=.35*wind) for i in range(8)]); lo=[tuft(140+i,gm,n=46,h=.07,w=.0018,spread=.05,lean=1.1,wind=.1,seg=4) for i in range(4)]
    def near(n,a,b): x=r.uniform(-6,6,n); y=r.uniform(.9,9,n); z=bank_h(x,y); q=bare_a(x,y,z); m=(z>.05)&(r.random(n)>a*q+b)&inwedge(x,y,C,0,36,.9); m&=(not hole)|(np.hypot(x-HOLE[0]-.1,y-HOLE[1]+.15)>.95+.25*pn(x*3,y*3,0,29)); return np.stack([x,y,z-.005],-1)[m],q[m]
    P,q=near(9000 if not hole else 5200,1.12,-.1); scatter('gr',T,P,yaws(r,len(P)),r.uniform(.5,1.1,len(P))*(1-.45*q),rng=r); P,q=near(9000,.93,-.1); scatter('lo',lo,P,yaws(r,len(P)),r.uniform(.5,1.3,len(P)),rng=r)
    n=16000; y=31+r.random(n)**1.5*150; x=r.uniform(-.62,.62,n)*y; z=bank_h(x,y); m=(z>.3)&(pn(x*.12,y*.12,0,25)>-.5); P=np.stack([x,y,z],-1)[m]; scatter('gf',T[1:4:2]+T[5:8:2],P,yaws(r,len(P)),r.uniform(1.4,3.0,len(P)),rng=r)
    # pebbles, crumbs of earth, dead stalks
    pm=pebmat(0.,dust=.7); Pb=[pebble(200+i,pm) for i in range(10)]; n=5200; x=r.uniform(-4,4,n); y=r.uniform(1.,8.5,n); z=bank_h(x,y); m=(r.random(n)<.35+.65*ss(z,.25,.05))&(pn(x*.9,y*.9,0,27)>-.35)&inwedge(x,y,C,0,34,.9); P=np.stack([x,y,z],-1)[m]; s=.006+.035*r.random(len(P))**5+.012*r.random(len(P)); P[:,2]+=s*.10; scatter('peb',Pb,P,r.uniform(-.4,.4,(len(P),3))+np.c_[np.zeros((len(P),2)),r.uniform(0,6.28,len(P))],s,rng=r)
    cm=earthmat(name='clod'); Cl=[]
    for i in range(6): o=rock(230+i,cm,3,(1,.85,.7),9,1.6,'clod'); [o.data.attributes.new(a,'FLOAT','POINT').data.foreach_set('value',np.full(len(o.data.vertices),v,np.float32)) for a,v in(('bare',1.),('wet',.10 if hole else 0.))]; Cl.append(o)
    n=5000; x=r.uniform(-3.5,3.5,n); y=r.uniform(.9,7.5,n); z=bank_h(x,y); q=bare_a(x,y,z); m=(r.random(n)<q*.8)&(z>.1); P=np.stack([x,y,z],-1)[m]; scatter('crumb',Cl,P,r.uniform(0,6.28,(len(P),3)),.003+.011*r.random(len(P))**4,rng=r)
    sm=mat('deadstalk'); sm=sm.end(sm.n('BsdfPrincipled',{'Base Color':sm.mix(sm.rnd(),(.42,.33,.19),(.22,.16,.09)),'Roughness':.7})); st=[]
    for i in range(5): L=np.linspace(-.5,.5,9); b=Bag(); v,f=tube(np.stack([L,.03*np.sin(L*4+i),.02*np.cos(L*5+i)],-1),.006,5); b.add(v,f); st.append(b.obj(f'stalk{i}',sm))
    n=420; x=r.uniform(-3.5,4.5,n); y=shore(x)-r.random(n)**1.4*4.2; z=bank_h(x,y); P=np.stack([x,y,z+.008],-1); m=inwedge(x,y,C,0,34,1.4)&(r.random(n)>.6*bare_a(x,y,z)); P=P[m]; k=len(P); scatter('stk',st,P,np.stack([r.normal(0,.1,k),r.normal(0,.06,k),r.uniform(0,6.28,k)],-1),np.stack([r.uniform(.08,.5,k),r.uniform(.3,.8,k),r.uniform(.3,.8,k)],-1),rng=r)
    # stones at the water's edge, limestone in the far bank
    lm=limestone('lime',moss=.12,wz=0.)
    for i,(X,Y,s) in enumerate([(-2.7,6.7,.30),(-3.25,6.35,.20),(-2.2,7.35,.17),(-1.75,7.2,.09),(-3.9,7.0,.42),(-2.9,7.7,.22)] if not hole else [(-1.7,6.4,.26),(-1.2,6.75,.14),(-2.4,6.2,.33),(1.2,7.3,.2),(1.75,7.35,.32),(.4,7.4,.10)]): rock(300+i,lm,5,(1,.8,.6),link=True,loc=(X,Y,bank_h(np.array([X]),np.array([Y]))[0]+s*.12),size=s,yaw=i*1.7)
    lf=limestone('limefar',S=.35); B=[rock(320+i,lf,4,(1.,.8,.75)) for i in range(6)]; n=700; y=34+r.random(n)**1.3*330; x=r.uniform(-.65,.65,n)*y; z=bank_h(x,y); m=fbm(x/16,y/16,0,5,seed=17)>.1; P=np.stack([x,y,z],-1)[m]; k=len(P); scatter('bf',B,P,np.stack([r.normal(0,.2,k),r.normal(0,.2,k),r.uniform(0,6.28,k)],-1),.25+1.9*r.random(k)**4,rng=r)
    hills(r,bank_h,C,y0=40,y1=520,spread=.65,nt=330,nj=260,ns=1300)
    if hole: hole_patch(r,Cl,cm,C,stage,t,wind,wa)
def flora(big=False):
    bk=bark(); ol=leafmat('oakleaf',(.045,.075,.018),(.095,.13,.035),(.20,.17,.06),(.26,.20,.08),dry=(.55,1.1),tr=.38); jl=leafmat('junleaf',(.030,.055,.020),(.055,.085,.030),(.13,.10,.04),(.16,.12,.05),dry=(.6,1.2),tr=.2); sl=leafmat('shrubleaf',(.06,.085,.030),(.12,.14,.055),(.25,.19,.09),(.30,.22,.10),dry=(.4,1.),tr=.35)
    return dict(oak=[tree(400+i,ol,bk,H=6.+i*.6,nleaf=26000,size=.11) for i in range(4)],jun=[juniper(420+i,jl,bk,H=3.+i*.5) for i in range(4)],shr=[shrub(440+i,sl,bk,R=.8) for i in range(4)])
def hills(r,hf,C,y0,y1,spread,nt,nj,ns,F=None):
    F=F or flora()
    for k,n,s in(('oak',nt,(.55,1.15)),('jun',nj,(.45,1.25)),('shr',ns,(.5,1.9))):
        y=y0+(y1-y0)*r.random(n*3)**1.5; x=C[0]+r.uniform(-spread,spread,n*3)*y; q=fbm(x/45,y/45,0,3,seed={'oak':31,'jun':32,'shr':33}[k]); o=np.argsort(-q+r.normal(0,.35,len(q)))[:n]; x,y=x[o],y[o]; P=np.stack([x,y,hf(x,y)-.05],-1); P=P[P[:,2]>.35]; scatter(k,F[k],P,yaws(r,len(P),.06),np.stack([r.uniform(*s,len(P))]*3,-1)*np.stack([r.uniform(.85,1.2,len(P)),r.uniform(.85,1.2,len(P)),r.uniform(.8,1.15,len(P))],-1),rng=r)
    return F
HOLE=(-.12,3.25)
def hole_patch(r,Cl,cm,C,stage=None,t=0.,wind=1.,wa=0.):
    """the small hole, just filled in: a low patted mound of darker, damper earth with loose crumbs round it, and the stick that dug it"""
    n=520; g=np.linspace(-.95,.95,n); X,Y=np.meshgrid(HOLE[0]+g,HOLE[1]+g,indexing='ij'); dx,dy=X-HOLE[0],Y-HOLE[1]; a=np.arctan2(dy,dx); d=np.hypot(dx,dy*1.12)*(1+.24*pn(np.cos(a)*1.3,np.sin(a)*1.3,0,41)+.12*pn(np.cos(a)*4,np.sin(a)*4,0,42)); m=ss(d,.44,.04)*(.78+.42*pn(X*3.6,Y*4.4,0,45)); m=np.maximum(m,.55*ss(np.hypot((dx+.27)*.9,(dy+.10)*1.25),.30,.03)); q_=1. if not stage else .45; fr=ss(d,.60,.30); base=bank_h(X,Y); lump=fbm(X*14,Y*14,0,5,.6,seed=43); z=base+.004+.115*q_*m*(1+.10*lump)+.013*q_*fr*np.clip(lump,-.3,2)+.006*fr*fbm(X*50,Y*50,0,3,seed=44)-.018*np.exp(-((d-.47)/.07)**2)
    for px,py in((-.10,.03),(.08,-.06),(.02,.11),(.16,.07),(-.05,-.12)): z-=.014*np.exp(-(((dx-px)/.075)**2+((dy-py)/.055)**2)**2)   # patted flat by hand
    e=np.maximum(np.abs(dx),np.abs(dy)); z-=.03*ss(e,.80,.95); o=obj('mound',np.stack([X,Y,z],-1).reshape(-1,3),gridfaces(n,n),bpy.data.materials['clod'],attrs=dict(bare=np.ones(n*n),wet=((.36 if not stage else .22)*fr*(.9+.2*lump)).ravel()))
    from scipy.ndimage import map_coordinates
    def top(x,y):
        i_,j_=(x-HOLE[0]+.95)/1.9*(n-1),(y-HOLE[1]+.95)/1.9*(n-1); inn=(np.abs(x-HOLE[0])<.90)&(np.abs(y-HOLE[1])<.90); return np.where(inn,map_coordinates(z,[i_,j_],order=1,mode='nearest'),bank_h(x,y))
    if stage:
        import scenes5; scenes5.sprouts(r,stage,top,t,wind,wa); k=110
    else: k=1300
    # crumbs thrown out more to one side than the other, thinning with distance
    a=r.uniform(0,6.28,k); fa=r.random(k)<.5; a[fa]=r.normal(3.5,.55,fa.sum()); q=.10+np.abs(r.normal(.20,.15,k))+(r.gamma(1.4,.13,k))*fa; P=np.stack([HOLE[0]+q*np.cos(a),HOLE[1]+q*np.sin(a)*.9],-1); scatter('spoil',Cl,np.c_[P,top(P[:,0],P[:,1])+.002],r.uniform(0,6.28,(k,3)),.0025+.018*r.random(k)**5,rng=r)
    if stage: return
    # the stick that dug it: a broken branch, forked at the thick end, its point dark with earth, resting on the mound's foot and on the ground
    def branch(p0,az,L,R0,R1,bend,sd,B,nn=60):
        q=np.random.default_rng(sd); s_=np.linspace(0,1,nn); th=az+bend*np.sin(s_*2.4)+.16*np.interp(s_,np.linspace(0,1,7),q.normal(size=7)); xy=np.array(p0[:2])+np.cumsum(np.stack([np.cos(th),np.sin(th)],-1),0)*L/nn; rad=np.interp(s_,[0,.03,.09,.93,1.],[.25*R0,.75*R0,R0,R1,R1*.8])*(1+.09*np.interp(s_,np.linspace(0,1,22),q.normal(size=22)))
        for kk in q.uniform(.15,.9,4): rad=rad*(1+.30*np.exp(-((s_-kk)/.012)**2))
        return xy,rad,s_
    B=Bag(); xy,R,s_=branch((HOLE[0]+.30,HOLE[1]-.30),.36,.66,.0115,.0165,.35,5,B); gz=top(xy[:,0],xy[:,1]); ln=np.polyfit(s_,gz,1); zz=np.polyval(ln,s_)+.012*np.sin(s_*3.); zz+=np.sort(gz-zz)[-7]+.004; P=np.c_[xy,zz+R*.35]; v,f=tube(P,R,14); d_=v-np.repeat(P,14,0); v=v+d_*(.22*fbm(v[:,0]*60,v[:,1]*60,v[:,2]*60,4,seed=47)-.10*ss(np.abs(pn(np.repeat(s_,14)*5,np.tile(np.arange(14),60)*.9,0,48)),.10,.0))[:,None]; B.add(v,f)
    c_=P[-1]; q=np.linspace(0,1,8)[:,None]; v,f=tube(c_+(P[-1]-P[-3])/np.linalg.norm(P[-1]-P[-3])*.012*q,.0155*(1-q[:,0]**2*.9)+.0004,14); B.add(v,f)     # broken end
    for i0,da,LL,r0 in((44,.75,.17,.0085),(50,-.85,.10,.0065),(26,.95,.035,.0055),(33,-1.0,.020,.0050),(14,-.9,.014,.0045)):
        an=math.atan2(*(xy[i0]-xy[i0-3])[::-1])+da; m_=16; u=np.linspace(0,1,m_); c=P[i0]+np.stack([np.cos(an+.35*u*np.sign(-da))*LL*u,np.sin(an+.35*u*np.sign(-da))*LL*u,LL*(.30 if LL>.05 else .8)*u*(1-.7*u*(LL>.05))],-1); g_=top(c[:,0],c[:,1])+.003; c[:,2]=np.maximum(c[:,2],g_); v,f=tube(c,r0*np.interp(u,[0,.15,.9,1],[1.25,1.,.55,.3]),9); B.add(v,f)
    sb=bark('stickbark',((.13,.088,.055),(.33,.245,.16))); B.obj('stick',sb,link=True)
# ============================================================ wide valley: "hillside" and "dusk"
class Valley:
    def __init__(s,A=26.,hw=5.,z0=0.,sl=.006,floor=75.,side=95.,seed=50,far=(3800,9500,1500)): s.A,s.hw,s.sl,s.floor,s.side,s.seed,s.far=A,hw,sl,floor,side,seed,far
    def xc(s,y): return s.A*(np.sin(y/62+.6)+.55*np.sin(y/27+2.)*ss(y,900,60))*ss(y,-30,70)+2.2*s.A*np.sin(y/310+.2)*ss(y,40,500)
    def d(s,x,y): e=.5; g=(s.xc(y+e)-s.xc(y-e))/(2*e); return (x-s.xc(y))/np.sqrt(1+g*g)
    def wz(s,y): return s.sl*np.asarray(y)
    def h(s,x,y):
        w=s.hw*(1+.25*np.sin(y/19)+.3*pn(y*.05,0,0,s.seed)); d=np.abs(s.d(x,y)); e=d-w-.7*pn(x*.35,y*.35,0,s.seed+1); z=np.where(e>0,.9*(1-np.exp(-np.maximum(e,0)/1.6))+.010*np.maximum(e,0),-1.1*(1-np.exp(np.minimum(e,0)/1.8))); z=z+ss(e,0,12)*.45*fbm(x*.05,y*.05,0,4,seed=s.seed+2)
        up=ss(d+30*fbm(x/130,y/130,0,3,seed=s.seed+3),s.floor,s.floor+420); z=z+up*(s.side+.42*s.side*fbm(x/210,y/210,0,6,.52,seed=s.seed+4,ridge=True)+5*fbm(x/28,y/28,0,4,seed=s.seed+5)); a,b,H=s.far; r=np.hypot(x,y); m=ss(y+500*fbm(x/2400,y/2400,0,3,seed=s.seed+6),a,b); z=z+m*H*(.60+.17*fbm(x/3000,y/3000,0,8,.43,seed=s.seed+7,ridge=True)+.24*fbm(x/3600,y/3600,0,3,seed=s.seed+8)+.22*np.exp(-((x-1700)/2600)**2)); return z+s.wz(np.minimum(y,2500))
def valley_ground(V,C,yaw,fov,h,name='valley',grass=((.10,.125,.028),(.24,.20,.075)),t=0.,calm=0.,rip=1.,**k):
    E=earthmat(name=name,far=True,grass=grass); fan(V.h,E,C,yaw,fov,h=h,attrs=dict(bare=lambda x,y,z:np.clip(.55*ss(fbm(x/9,y/9,0,4,seed=61),.25,.7)+.7*ss(np.abs(V.d(x,y)),V.hw+3,V.hw+.6),0,1),wet=lambda x,y,z:ss(z-V.wz(y),.22,.04)*(np.abs(V.d(x,y))<V.hw+5),gravel=lambda x,y,z:ss(z-V.wz(y),.45,.1)*(np.abs(V.d(x,y))<V.hw+6)*ss(pn(x*.07,y*.07,0,62),-.35,.15),rocky=lambda x,y,z:ss(fbm(x/40,y/40,0,6,.58,seed=63)+.25*(np.hypot(x,y)>1500),.62,.95)*.8),**k)
    n=1500; y=np.concatenate([np.linspace(-40,300,900),np.linspace(301,1900,600)]); m=15; q=np.linspace(-1,1,m)*(V.hw*1.7+2); g=np.gradient(V.xc(y),y); nn=np.stack([1/np.sqrt(1+g*g),-g/np.sqrt(1+g*g)],-1); X=V.xc(y)[:,None]+q*nn[:,:1]; Y=y[:,None]+q*nn[:,1:]; Z=V.wz(Y); obj('river',np.stack([X,Y,Z],-1).reshape(-1,3),gridfaces(n,m),watermat(t,rip=rip,flow=(0,-1,0),deep=(.018,.030,.022),clear=1.6,name='river'),attrs=dict(depth=(Z-V.h(X,Y)).ravel(),calm=np.full(n*m,calm)))
def hillside(O):
    t=float(O.get('t',0)); r=np.random.default_rng(int(O.get('seed',5))); V=Valley(A=34,hw=8.5,floor=95,side=80,far=(3300,8800,1450)); x0,y0=-62.,-40.; lift=36.; C0=(x0,y0)
    # the knoll we stand on
    base=V.h; V.h=lambda x,y:base(x,y)+lift*np.exp(-(((x-x0+16)/40)**2+((y-y0+8)/34)**2)**1.3)+.10*pn(x*.6,y*.6,0,70)*ss(np.hypot(x-x0,y-y0),60,10); g=float(V.h(np.array([x0]),np.array([y0]))[0]); C=(x0,y0,g+1.75)
    S=sky.world(23.,72.,strength=.115,sun=6.4,suncol=(1,.76,.48),aerosol=1.3,cloud=.8,cth=.55,cscale=.9,lit=(13,11.5,9.5),shade=(6.,6.2,6.9),glow=.3,fill=1.,seed=5.1); haze(S,5200.,(.60,.68,.80),(1.05,.92,.74),pw=2.5,h=1500.,k=.95); yaw=14.; cam(C,yaw,-6.6,32,70.,11.)
    valley_ground(V,C,yaw,72,h=20.,t=t,r0=1.2,R=15000,k=.0016,na=1000,grass=((.115,.150,.032),(.29,.24,.085)))
    F=flora(); bk=bpy.data.materials['bark']; pl=leafmat('planeleaf',(.085,.135,.025),(.15,.20,.045),(.28,.25,.07),(.33,.27,.08),dry=(.5,1.1),tr=.45); F['pla']=[tree(460+i,pl,bk,H=9.+i,nleaf=17000,size=.21) for i in range(4)]; F['pop']=[juniper(480+i,pl,bk,H=9+i,n=4200) for i in range(2)]
    def put(k,P,s,j=.2): n=len(P); scatter(k+'v',F[k],P,yaws(r,n,.05),(r.uniform(*s,n))[:,None]*r.uniform(1-j,1+j,(n,3)),rng=r)
    n=2600; y=20+r.random(n)**1.7*1700; q=r.choice([-1,1],n)*(V.hw+2.2+np.abs(r.normal(0,8,n))); x=V.xc(y)+q; m=(pn(x*.02,y*.02,0,71)+r.normal(0,.2,n)>-.02)&(np.abs(V.d(x,y))>V.hw+2.5)&((q>0)|(y>520)|(r.random(n)<.13)); P=np.stack([x,y,V.h(x,y)-.1],-1)[m]; k=r.random(len(P)); put('pla',P[k<.74],(.55,1.3)); put('shr',P[k>.8],(1.,2.6))
    for k,n,s,sd in(('oak',1300,(.6,1.35),72),('jun',1500,(.6,1.5),73),('shr',5200,(.5,2.),74)):
        y=y0+12+r.random(n*3)**1.7*2300; a=np.radians(yaw+r.uniform(-38,38,n*3)); x=x0+np.tan(a)*(y-y0); e=np.abs(V.d(x,y)); q=fbm(x/95,y/95,0,3,seed=sd)+.5*ss(e,60,200)+r.normal(0,.25,n*3); q[(e<V.hw+7)]=-9; q-=1.6*(y<330)*(V.d(x,y)<0)*(k!='shr')*ss(np.degrees(np.arctan2(x-x0,y-y0))-yaw,-26,-14); q[np.hypot(x-x0,y-y0)<(40 if k!='shr' else 9)]=-9; o=np.argsort(-q)[:n]; put(k,np.stack([x[o],y[o],V.h(x[o],y[o])-.08],-1),s)
    gm=grassmat('grassh',dry=(.10,.62)); T=grassset(t,[dict(seed=500+i,mat=gm,n=80,h=[.28,.42,.55][i%3],w=.003,spread=.09,ears=.35*(i%2),wind=.4,az=.4) for i in range(9)])
    for nm,n,R0,R1,s in(('g0',15000,1.4,17,(.5,1.15)),('g1',17000,15,80,(1.2,2.6))):
        d=np.sqrt(r.uniform(R0**2,R1**2,n)); a=np.radians(yaw+r.uniform(-37,37,n)); x,y=x0+d*np.sin(a),y0+d*np.cos(a); m=(pn(x*.25,y*.25,0,75)+r.normal(0,.3,n)>-.35)&(np.abs(V.d(x,y))>V.hw+2); P=np.stack([x,y,V.h(x,y)-.01],-1)[m]; scatter(nm,T,P,yaws(r,len(P)),r.uniform(*s,len(P)),rng=r)
    lm=limestone('limeh',moss=.10,S=.8)
    scatter('frame',[F['oak'][1]],np.array([[x0+15*math.sin(math.radians(yaw-29)),y0+15*math.cos(math.radians(yaw-29)),float(V.h(np.array([x0+15*math.sin(math.radians(yaw-29))]),np.array([y0+15*math.cos(math.radians(yaw-29))]))[0])-.1]]),np.array([[0,.05,1.3]]),[.95])
    for i,(d,a,s) in enumerate([(6.5,-19,.62),(7.6,-14.,.36),(5.4,-24,.42),(13,22,.9),(14.5,27,1.3),(17,17,.5)]): X=x0+d*math.sin(math.radians(yaw+a)); Y=y0+d*math.cos(math.radians(yaw+a)); rock(520+i,lm,6 if i<3 else 5,(1.1,.85,.62),link=True,loc=(X,Y,float(V.h(np.array([X]),np.array([Y]))[0])+s*.18),size=s,yaw=i*2.1)
    lf=limestone('limehf',S=.3,base=((.20,.18,.14),(.42,.38,.30))); B=[rock(540+i,lf,4,(1.,.8,.7)) for i in range(5)]; n=2600; y=y0+15+r.random(n)**1.6*1300; a=np.radians(yaw+r.uniform(-38,38,n)); x=x0+np.tan(a)*(y-y0); m=fbm(x/40,y/40,0,6,.58,seed=63)>.12; P=np.stack([x,y,V.h(x,y)],-1)[m]; k=len(P); scatter('bh',B,P,np.stack([r.normal(0,.2,k),r.normal(0,.2,k),r.uniform(0,6.28,k)],-1),.25+1.7*r.random(k)**4,rng=r)
def dusk(O):
    t=float(O.get('t',0)); r=np.random.default_rng(int(O.get('seed',6))); V=Valley(A=12.,hw=7.6,sl=0.,floor=60,side=46,far=(2600,8200,1250),seed=80); y0=0.; x0=float(V.xc(np.array([y0]))[0])-1.5; C=(x0,y0,1.45); yaw=6.
    S=sky.world(-.8,yaw+5.,sky_el=1.2,strength=.16,sun=.0,suncol=(1,.5,.25),aerosol=2.0,ozone=2.5,cloud=.85,cth=.50,cscale=.8,lit=(25.,8.6,3.4),shade=(2.2,1.9,2.9),glow=1.2,glowcol=(1,.50,.18),fill=1.3,seed=8.4,cpow=3.); haze(S,2700. if O.get('old')=='1' else 2300.,(.33,.28,.36),(2.1,.98,.42),pw=10,h=300. if O.get('old')=='1' else 420.,k=1.); HAZE['int']=O.get('old')!='1'; cam(C,yaw,2.0,31,20.,4.)
    valley_ground(V,C,yaw,74,h=1.45,t=t,calm=.80,rip=1.,r0=1.,R=13000,k=.0012,na=900,grass=((.06,.075,.02),(.15,.12,.05)))
    F=flora(); ol=bpy.data.materials['oakleaf']; F['near']=[tree(406+i,ol,bpy.data.materials['bark'],H=6.+i*.8,nleaf=34000,size=.075,real=True) for i in range(3)]
    def put(k,P,s):
        if k=='oak' and O.get('old')!='1':
            q=np.hypot(P[:,0]-x0,P[:,1])<110; put('near',P[q],s); P=P[~q]
        n=len(P); scatter(k+'d',F[k],P,yaws(r,n,.05),(r.uniform(*s,n))[:,None]*r.uniform(.82,1.2,(n,3)),rng=r)
    for k,n,s,sd,e0 in(('oak',420,(.6,1.35),82,5),('jun',360,(.5,1.4),83,5),('shr',1500,(.6,2.2),84,2.2)):
        y=8+r.random(n*3)**1.7*900; a=np.radians(yaw+r.uniform(-39,39,n*3)); x=x0+np.tan(a)*y; e=np.abs(V.d(x,y)); q=fbm(x/50,y/50,0,3,seed=sd)+r.normal(0,.25,n*3); q[e<V.hw*1.35+e0]=-9; q[(np.hypot(x-x0,y)<30)&(k!='shr')]=-9; o=np.argsort(-q)[:n]; put(k,np.stack([x[o],y[o],V.h(x[o],y[o])-.08],-1),s)
    wind=float(O.get('wind',.45)); R=reedset(t,wind,9,3,lod=.8,seed0=20); n=30000; y=3+r.random(n)**1.6*190; sd=r.choice([-1,1],n); x=V.xc(y)+sd*(V.hw+r.uniform(-1.4,3.6,n)); z=V.h(x,y); m=(z>-.55)&(z<.55)&(pn(x*.11+sd*7,y*.11,0,85)+r.normal(0,.12,n)>.02)&inwedge(x,y,C,yaw,40,4.); P=np.stack([x,y,z-.03],-1)[m]; k=900; yy=r.uniform(6.2,10.5,k); xx=V.xc(yy)+V.hw*(1+.25*np.sin(yy/19))+r.normal(-.9,.7,k); q=np.stack([xx,yy,np.maximum(V.h(xx,yy),-.6)-.03],-1); P=np.r_[P,q[(q[:,2]<.4)&(xx-x0>1.9)]]; print('reeds',len(P)); plantreeds('bedd',R,P,r,t,wind,.3)
    gm=grassmat('grassd'); T=[tuft(560+i,gm,n=80,h=[.3,.45][i%2],w=.003,spread=.09,ears=.3*(i%2),wind=.2) for i in range(6)]; n=26000; y=2+r.random(n)**1.6*120; a=np.radians(yaw+r.uniform(-40,40,n)); x=x0+np.tan(a)*y; z=V.h(x,y); m=(z>.15); P=np.stack([x,y,z-.01],-1)[m]; scatter('gd',T,P,yaws(r,len(P)),r.uniform(.7,1.9,len(P)),rng=r)
    lm=limestone('limed',moss=.1,wz=0.)
    gr=[(r.uniform(7,60),r.choice([-1,1])) for _ in range(6)]
    for i in range(30):
        c=gr[r.integers(0,6)]; y=max(6.5,c[0]+r.normal(0,1.6+c[0]*.03)); sd=c[1]; x=float(V.xc(np.array([y]))[0])+sd*(V.hw+r.normal(-.5,.9)); s=.10+.75*r.random()**2.2; rock(570+i,lm,5,(1.1,.85,.78),link=True,loc=(x,y,max(float(V.h(np.array([x]),np.array([y]))[0]),-.25)+s*.30),size=s,yaw=i,tilt=.3)
