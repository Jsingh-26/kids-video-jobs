"""Small rooms that stand alone: `toilet` (1.30 x 1.95 m) and `jars` (ground-floor pantry). Also the ash-packed window. Local metres, floor z=0, door side at y=0, looking +y."""
import bpy, math, numpy as np, geo as g, geo2 as g2, mats as M
fb=g.fbm; rad=math.radians
def soft(V,k=.02,f=1.,s=0): return V+k*np.stack([fb(V+s,f,3,s+i) for i in range(3)],1)
def pl(q,axis,val,sgn):
    """plaster smear where a timber meets a wall face"""
    o=(q[0][:,axis]-val)*sgn; return (q[0],q[1],{**q[2],'pl':(np.clip(1-o/.018,0,1)*.95).astype(np.float32)})
def lamp(S,name,loc,to,w,h,e,col,vis=False):
    from mathutils import Vector
    l=bpy.data.lights.new(name,'AREA'); l.shape='RECTANGLE'; l.size=w; l.size_y=h; l.energy=e; l.color=col; o=bpy.data.objects.new(name,l); o.location=loc; o.rotation_euler=(Vector(loc)-Vector(to)).to_track_quat('Z','Y').to_euler(); o.visible_camera=vis; S.collection.objects.link(o); return o
def damp(V,z0=0.,h=.4): return {'damp':(np.clip(1-(V[:,2]-z0)/h,0,1)*.55).astype(np.float32)}
def air(box,d,col=(1.,.95,.87)):
    """thin dusty air so the one shaft of sun can be seen"""
    b=M.NB('air'); v=b.n('VolumeScatter',Color=col+(1.,),Density=d,Anisotropy=.35); o=b.t.nodes.new('ShaderNodeOutputMaterial'); b.t.links.new(v,o.inputs[1]); x0,x1,y0,y1,z0,z1=box; V=np.array([[x,y,z] for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)],float); F=np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]); g.mesh('air',V,F,{},b.m,smooth=False).visible_shadow=False      # else the contact-dirt probe takes the box of dusty air for a wall
def grains(name,P,size,asp,mat,seed,ncol=1):
    """a skin of seeds on a heap: P points, instances of little ellipsoids"""
    r=np.random.default_rng(seed); pr=[]
    for i in range(3): V,F,_=g.rock(900+i+seed,2,.95,.04); V=V/np.abs(V).max(0)*.5*np.array(asp); o=g.mesh(f'{name}_g{i}',V,F,{},mat,loc=(0,0,-50)); pr.append(o)
    n=len(P); g.scatter(name,P,size*r.uniform(.8,1.15,n),r.uniform(-.7,.7,(n,3))*[1,1,0]+r.uniform(-3.1,3.1,(n,1))*[0,0,1.],pr,seed)
def seedmat(name,c0,c1,ro=.55):
    b=M.NB(name); ri=b.n('ObjectInfo',out=5); co=b.n('TexCoord',out=3); c=b.mix(ri,c0,c1); c=b.mix(b.mul(b.ss(b.noise(co,3.,3.),.45,.7),.4),c,c0); return b.out(b.bsdf(c,ro,None,.3),c0)
def heap(x,y,z,R,h,size,n,seed,flat=False):
    r=np.random.default_rng(seed); t=r.uniform(0,6.283,n); d=np.sqrt(r.random(n)); q=np.c_[d*np.cos(t),d*np.sin(t)]; zz=h*(1-d**1.6)+.012*fb(np.c_[q*2.2,q[:,0]*0+seed],1.,3,seed); return np.c_[x+q[:,0]*R,y+q[:,1]*R,z+zz+r.uniform(-.3,.4,n)*size*.5]
def heapbase(name,x,y,z,R,h,mat,seed):
    a=np.linspace(0,2*np.pi,40,endpoint=False); d=np.linspace(0,1,14); D,A_=np.meshgrid(d,a,indexing='ij'); q=np.c_[(D*np.cos(A_)).ravel(),(D*np.sin(A_)).ravel()]; V=np.c_[x+q[:,0]*R,y+q[:,1]*R,z-.004+h*(1-D.ravel()**1.6)+.012*fb(np.c_[q*2.2,q[:,0]*0+seed],1.,3,seed)]; g.mesh(name,V,g.grid_faces(14,40,wv=True),{},mat)
# ================================================================== the smallest room in the house
def toilet(S,m):
    X,Y,H=.65,1.95,2.45; wn=(-1.4,-.4,.98,1.36,1.78,2.14)
    V,F,At=g.wall('wc',[(-X-.35,X+.35,-.42,Y+.4,-.5,H+.35)],[(-X,X,0,Y,-.05,H),(-.40,.44,-1,.1,-.05,1.86),wn,(-1.4,-.80,.90,1.44,1.86,2.40),(-.105,.105,1.40,1.86,-.45,.2)],.013,41,amp=1.0,soft=6,sag=0.)
    p=V; w=(np.abs(np.abs(V[:,0])-X)<.05)|(np.abs(V[:,1]-Y)<.05); sx=(np.abs(np.abs(V[:,0])-X)<.05)&(V[:,1]<Y-.02); V=V+np.where(sx[:,None],[[1.,0,0]],[[0,1.,0]])*(w*(.026*fb(p,1.1,2,4)+.012*fb(p,3.1,3,5)))[:,None]; g.mesh('wc',V,F,{**At,**damp(V)},m['lime'])
    for q in([[-1.2,-2.6,0],[-1.2,-.3,0],[-1.2,-.3,2.5],[-1.2,-2.6,2.5]],[[1.2,-2.6,0],[1.2,-.3,0],[1.2,-.3,2.5],[1.2,-2.6,2.5]],[[-1.2,-2.6,0],[1.2,-2.6,0],[1.2,-2.6,2.5],[-1.2,-2.6,2.5]],[[-2.5,-3,2.5],[2.5,-3,2.5],[2.5,-.38,2.5],[-2.5,-.38,2.5]],[[-2.5,-3,-.02],[2.5,-3,-.02],[2.5,-.38,-.02],[-2.5,-.38,-.02]]): g.mesh('corr',np.array(q,float),np.array([[0,1,2,3]]),{},m['wood'],smooth=False)   # dim passage behind the camera
    # two built benches, plaster over stone, rounded by use, the gap between them open to the pipe
    for i,(x0,x1) in enumerate(((-X-.03,-.098),(.092,X+.03))):
        V,F,At=g.wall(f'bench{i}',[(x0,x1,1.42,Y+.05,-.05,.40)],[],.0075,150+i,amp=.75,soft=9,sag=0.); c=(x0+x1)/2; V=V.copy(); u=np.clip((V[:,2]-.3)/.1,0,1); V[:,2]-=u*(.016*np.exp(-((V[:,0]-c)/.17)**2-((V[:,1]-1.62)/.16)**2)+.007*fb(V,3.,3,9)); V[:,1]+=.02*(V[:,2]<.25)*(.25-V[:,2])*2*(V[:,1]<1.5); V=soft(V,.010,2.1,60+i); g.mesh('bench',V,F,{**At,**damp(V,0,.2)},m['benchm'])
    # clay pipe set in the gap: collar at the floor, dark bore
    V,F,At=g.lathe([(.052,-.40),(.052,.0),(.050,.035),(.062,.045),(.070,.03),(.071,.008),(.066,-.02),(.064,-.40)],64,.02,7,70); g.mesh('pipe',V+[0,1.56,-.088],F,At,m['pot']); V,F,At=g.lathe([(.047,-.62),(.0475,-.06),(.049,.0),(.051,.02)],40,.01,8,30); g.mesh('bore',V[:, :]+[0,1.56,-.115],F[:,::-1],At,m['pot'])
    V=np.array([[-.05,1.51,-.35],[.05,1.51,-.35],[.05,1.61,-.35],[-.05,1.61,-.35]]); g.mesh('dk',V,np.array([[0,1,2,3]]),{},M.dark())
    V,F,At=g.paving((-.8,.8,-1.4,1.75),.009,lambda q:~((np.abs(q[:,0])<.104)&(q[:,1]>1.405)),lambda q:q[:,0]*0,23); V=V.copy(); q3=np.c_[V[:,:2],V[:,0]*0]; V[:,2]=np.maximum(V[:,2],-.006+.005*fb(q3,5.,3,2))+.012; g.mesh('floor',V,F,At,m['floor'])
    # a pour hole for a jar of water by the door, timber lintel, niche shelf, jug, folded linen, rush broom
    wd=[pl(g2.log((-.62,-.33,1.93),(.68,-.33,1.94),.17,701,.7),1,-.42,-1),pl(g2.log((-.60,-.12,1.93),(.66,-.12,1.94),.17,702,.7),1,9,-1),g2.log((-X-.22,.90,2.185),(-X-.22,1.44,2.19),.09,703,.6)]
    for i,x in enumerate(np.arange(-.5,.7,.3)): wd.append(g2.log((x,-.1,H-.06),(x+.02,Y+.1,H-.05),.12,710+i,.1,.1,8))
    V,F,At=g.join(wd); g.mesh('wcw',V,F,At,m['wood'])
    J=g.cached('jugp',lambda:g.jug(5,.27)); a_=g.mesh('jug',*J,m['jug']); a_.location=(-.50,.93,.014); a_.rotation_euler[2]=.6
    V,F,At=g.hfield((-.12,.12,1.38,1.90),.006,lambda q:-.055-.02*np.exp(-(np.hypot(q[:,0],q[:,1]-1.56)/.075)**2)+.012*fb(np.c_[q,q[:,0]*0],9.,3,5),lambda q,z:np.hypot(q[:,0],q[:,1]-1.56)>.050); g.mesh('slot',V,F,damp(V,-.05,.2),m['benchm'])
    lamp(S,'door',(.02,.02,1.80),(.0,1.4,.5),.7,.25,4.2,(1.,.95,.87)); lamp(S,'win',(-.80,1.17,2.0),(.2,1.1,.8),.36,.36,3.,(.80,.89,1.)); air((-X-.02,X+.02,-.3,Y+.02,.02,H),.035)
# ================================================================== the pantry
def jars(S,m):
    X,Y,H=1.45,4.1,2.35; wn=(1.2,2.6,1.72,2.30,1.52,2.08)
    V,F,At=g.wall('pantry',[(-X-.4,X+.4,-.45,Y+.4,-.5,H+.35)],[(-X,X,0,Y,-.07,H),(-.42,.9,-1,.1,-.07,1.9),wn],.022,43,amp=1.6,soft=6,sag=.03); g.mesh('pantry',V,F,{**At,**damp(V,0,.7)},m['clay'])
    V,F,At=g.paving((-1.6,1.6,-1.2,4.2),.012,lambda q:q[:,0]>-9,lambda q:q[:,0]*0,29); V=V.copy(); q3=np.c_[V[:,:2],V[:,0]*0]; V[:,2]=np.maximum(V[:,2],-.004+.012*fb(q3,1.6,4,2)); g.mesh('floor',V,F,At,m['floor'])
    # a built bench along the left and the back, jars sunk in it to the shoulder
    for i,b in enumerate(((-X-.05,-X+.62,1.05,Y+.05,-.05,.34),(-X+.3,X+.05,Y-.62,Y+.05,-.05,.42))): V,F,At=g.wall(f'pb{i}',[b],[],.016,80+i,amp=1.3,soft=9,sag=.015); g.mesh('pb',V,F,{**At,**damp(V,0,.2)},m['clay'])
    r=np.random.default_rng(3); PJ=[(g.cached(('pj',k),lambda k=k:g.pithos([.98,.80,.66,.52][k],30+k,[4,3,2,2][k])),[.98,.80,.66,.52][k]) for k in range(4)]; made={}
    fill={}; bar=seedmat('barley','#a98448','#d8b878'); fav=seedmat('fava','#c39a3c','#e2bd62'); len_=seedmat('lentil','#5a4326','#8a6b3d',.5)
    def jar(k,x,y,z,rz,what=None,lid=False):
        q,h=PJ[k]; nm=f'j{k}'
        if k in made: o=bpy.data.objects.new(nm,made[k]); S.collection.objects.link(o)
        else: o=g.mesh(nm,*q,m['pot']); made[k]=o.data
        fc=math.atan2(-.60-y,.30-x); rz=fc-.3+(math.pi/4 if k==0 else math.pi/3 if k==1 else 1.9); o.location=(x,y,z); o.rotation_euler=(r.normal(0,.02),r.normal(0,.02),rz); R=.33*h
        if what: mt,sz,asp,n=what; hz=z+h*.925; heapbase('hb',x,y,hz,R*.50,.045*h/.8,mt,int(x*50+y*9)+90); grains(f'gr{x:.1f}{y:.1f}',heap(x,y,hz,R*.475,.045*h/.8,sz,n,int(x*50+y*9)+90),sz,asp,mt,int(abs(x)*31+y*7))
        if lid: V,F,At=g.lathe([(0,.03),(.45*R,.028),(.72*R,.012),(.78*R,.0),(.72*R,-.008),(0,-.004)],64,.03,int(y*9),50); g.mesh('lid',V+[x+.012,y,z+h*1.004],F,At,m['pot'])
    B=(bar,.0082,(1,.42,.40),5200); Fv=(fav,.0062,(1,.92,.80),5600); L=(len_,.0052,(1,1,.5),7000)
    for k,x,y,z,w,l in((1,-1.08,1.42,.06,B,0),(0,-1.10,2.10,.02,None,1),(1,-1.07,2.80,.08,None,0),(0,-1.05,3.55,.03,None,1),(1,-.42,3.83,.10,None,1),(1,.22,3.84,.12,None,0),(2,.84,3.86,.20,None,1),(3,-.98,.62,.0,Fv,0),(2,1.06,.98,.0,L,0),(3,.88,1.48,.0,None,0),(1,1.10,1.98,.0,None,1),(0,1.05,2.78,.0,None,0)): jar(k,x,y,z,r.uniform(0,6),w,l)
    B2=g.cached('bask2',lambda:g.basket(.2,.2,5)); o=g.mesh('bk',*B2,m['straw']); o.location=(-.55,1.22,.0); heapbase('hb2',-.55,1.22,.13,.185,.05,bar,5); grains('gb',heap(-.55,1.22,.13,.18,.05,.0082,6200,5),.0082,(1,.42,.40),bar,6); o=bpy.data.objects.new('bk2',o.data); o.location=(.55,2.35,0); o.rotation_euler[2]=1.; S.collection.objects.link(o)
    grains('spill',np.c_[r.normal(-.45,.16,260),r.normal(.92,.13,260),np.full(260,.012)],.0082,(1,.42,.40),bar,9)
    wd=[pl(g2.log((-.75,-.36,1.98),(1.2,-.36,1.99),.18,801,.7),1,-.45,-1),pl(g2.log((-.72,-.12,1.98),(1.2,-.12,1.99),.18,802,.7),1,9,-1),pl(g2.log((X-.12+.13,1.62,2.13),(X+.01,2.34,2.14),.12,803,.6),0,X,-1)]
    for i,y in enumerate(np.arange(.35,4.1,.56)): wd.append(g2.log((-X-.1,y,H-.10),(X+.1,y+.04*math.sin(i*3),H-.09),.15+.02*math.sin(i*5),810+i,.15,.1,8))
    wd.append(g2.log((-1.5,3.98,1.55),(1.5,3.99,1.56),.05,830)); V,F,At=g.join(wd); g.mesh('pw',V,F,At,m['wood']); V,F,At=g2.reedmat(3.1,4.4,6,.004,.011,.028); g.mesh('preeds',V+[-1.55,-.1,H+.0],F,At,m['straw'])
    # garlic and herb bunches from the pole, a ladle gourd
    for i,x in enumerate((-1.1,-.72,.45,.9)): q=g2.sticks(np.c_[r.normal(x,.012,60),r.normal(3.94,.012,60),np.full(60,1.53)],np.c_[r.normal(x,.05,60),r.normal(3.90,.035,60),r.uniform(1.12,1.28,60)],.0022,i,4,.08); g.mesh('herb',*q,m['reed'])
    lamp(S,'door',(.3,-1.7,2.0),(-.1,2.,.8),1.1,1.7,9.,(.88,.93,1.)); lamp(S,'win',(X+.36,1.98,1.86),(0,2.1,1.0),.44,.44,8.,(.80,.89,1.)); air((-X-.02,X+.02,-.3,Y+.02,.02,H),.05)
def build(cam,S,m):
    m=dict(m); m['clay']=M.clay3(0.,0.,'clayin'); m['lime']=M.lime3('limewc'); m['benchm']=M.lime3('limebench',('#c9b998','#dfd2b8'),.02); m['jug']=M.pot('jugplain','#a87b52','#cfa97c'); (plaster if cam=='plaster' else toilet if cam.startswith('toilet') else jars)(S,m)
# ================================================================== the window after the ash flows
def packed(S,m):
    """the opening filled to the lintel: thin bands, cream and grey, some of angular pumice, some of dust; a slumped foot on the sill, rootlets"""
    res=.005; xs=np.arange(-1.0,1.0,res); zs=np.arange(3.58,4.98,res); X,Z=np.meshgrid(xs,zs,indexing='ij'); x,z=X.ravel(),Z.ravel(); p=np.c_[x,x*0,z]; r=np.random.default_rng(2)
    h=z-3.6+.055*fb(np.c_[x*.7,x*0,x*0],1.,3,1)+.045*x+.010*fb(np.c_[x*4,x*0,z*3],1.,3,2); th=np.clip(r.lognormal(-3.75,.62,90),.006,.13); lay=np.r_[-.2,-.2+np.cumsum(th)]; n=len(lay); kind=r.choice([0,1,2],n,p=[.42,.30,.28]); tone=r.normal(0,1,n); k=np.clip(np.searchsorted(lay,h)-1,0,n-2); u=np.minimum(h-lay[k],lay[k+1]-h); e=np.clip(u/.004,0,1); K=kind[k]
    prof=np.where(K==0,.004,np.where(K==1,-.009,.010))+.004*tone[k]; foot=np.clip((4.02+.10*fb(np.c_[x*1.4,x*0,x*0],1.,3,8)-z)/.40,0,1)**1.7; clean=1-g.sstep(.10,.35,foot)
    y=.205+.24*foot+.028*fb(p,1.6,3,3)+clean*(prof*(.35+.65*e)+.008*fb(p*[1,1,3.],9.,3,4))+np.where(K==1,.010,.004)*fb(p,34.,3,5)+.012*foot*fb(p,8.,4,6)-.045*g.sstep(4.87,4.95,z)*(.5+.8*fb(np.c_[x*3,x*0,x*0],1.,3,7)); V=np.c_[x,y,z]
    b=M.NB('ash'); P=b.n('NewGeometry',out=0); s_=b.att('lay'); pu=b.att('pum'); f=b.noise(b.vec('MULTIPLY',P,(3.,3.,60.)),1.,5.,.6); c=b.mix(s_,'#8f887c','#d3c8b3'); c=b.mix(b.mul(b.ss(f,.45,.7),.35),c,'#857d70'); v=b.t.nodes.new('ShaderNodeTexVoronoi'); b.set(v.inputs['Vector'],b.vec('ADD',P,b.vec('MULTIPLY',b.n('TexNoise',out=1,Vector=P,Scale=60.),(.01,.01,.01)))); v.inputs['Scale'].default_value=88.; v2=b.t.nodes.new('ShaderNodeTexVoronoi'); b.set(v2.inputs['Vector'],P); v2.inputs['Scale'].default_value=310.
    gr=b.ss(b.sep(v.outputs['Color'],0),.45,.55); c=b.mix(b.mul(pu,b.mul(gr,.55)),c,b.mix(b.sep(v.outputs['Color'],1),'#a89d8c','#ece3d2')); c=b.mix(b.mul(pu,b.mul(b.ss(v.outputs['Distance'],.42,.62),.6)),c,'#5f574c'); c=b.mix(b.mul(b.ss(b.sep(v2.outputs['Color'],0),.93,.95),.6),c,'#5b534a'); c=b.mix(b.mul(b.ss(b.noise(P,1.3,4.),.45,.7),.35),c,'#b59f7c')
    hh=b.add(b.mul(b.mul(v.outputs['Distance'],b.mul(pu,gr)),-.010),b.add(b.mul(v2.outputs['Distance'],-.0018),b.mul(f,.0022))); mt=b.out(b.bsdf(c,.95,b.bump(hh),.1),'#b3a894')
    g.mesh('ash',V,g.grid_faces(len(xs),len(zs)),{'lay':np.clip(np.where(K==1,.62,.45)+.26*tone[k]*(1-foot)+.1*foot,0,1).astype(np.float32),'pum':(np.where(K==1,1.,np.where(K==2,.25,0.))*clean+.8*(1-clean)).astype(np.float32)},mt)
    q=lambda c:np.c_[c,c[:,0]*0]; hf=lambda c:3.606+np.maximum(0,.17*np.clip(1-(c[:,1]-.24)/(.20+.07*fb(q(c)*[1,0,0],2.2,3,5)),0,1)**1.3+.012*fb(q(c),7.,4,5)-.010); V2,F2,_=g.hfield((-1.0,1.0,.20,.54),.006,hf,lambda c,z:z>3.607); g.mesh('tongue',V2,F2,{'lay':np.full(len(V2),.6,np.float32),'pum':np.full(len(V2),.8,np.float32)},mt)
    rk=np.random.default_rng(4); pr=[]; pm=M.pumice('pumpk','#bdb29f','#ece3d3',.0012)
    for i in range(6): a=g.rock(80+i,3,.85,.10); pr.append(g.mesh(f'pk{i}',*a,pm,loc=(0,0,-60)))
    n=1500; c=np.c_[rk.uniform(-.95,.95,n),.30+.23*rk.random(n)**1.6]; zt=hf(c); s=np.clip(rk.lognormal(-5.,.6,n),.003,.034); g.scatter('pks',np.c_[c,zt+s*.25],s,rk.uniform(-3,3,(n,3)),pr,3)
    w=np.where(K==1)[0]; i=rk.choice(w,1500); s=np.clip(rk.lognormal(-4.75,.5,1500),.004,.030); g.scatter('pkw',np.c_[x[i],y[i]+s*.12,z[i]],s,rk.uniform(-3,3,(1500,3)),pr,5)
    R=[]                                                   # rootlets that found their way down later
    for i,(x0,L) in enumerate(((-.42,.62),(-.36,.33),(.62,.24),(-.05,.17))):
        zz=np.linspace(4.93,4.93-L,9); xx=x0+np.cumsum(rk.normal(0,.016,9)); yy=np.array([y[(np.abs(x-a_)+np.abs(z-b_)).argmin()] for a_,b_ in zip(xx,zz)])+.006+.012*rk.random(9); R.append(g.tube(np.c_[xx,yy,zz],np.linspace(.0045,.0008,9)*(1. if i<2 else .6),7,1.,i))
    V,F,At=g.join(R); g.mesh('roots',V,F,At,m['wood'])

# ================================================================== a hand's breadth of outside wall: real relief, not bump
def plaster(S,m):
    """0.80 x 0.46 m of straw clay at 0.5 mm a step, a broken patch with the rubble behind it. Wall in the xz plane, facing -y"""
    import cv2,os
    from scipy.ndimage import gaussian_filter as gf
    w,h,st=.92,.56,.00050; nx,nz=int(w/st),int(h/st); X,Z=np.meshgrid((np.arange(nx)+.5)*st-w/2,(np.arange(nz)+.5)*st,indexing='ij'); p=np.c_[X.ravel(),X.ravel()*0,Z.ravel()]; T=lambda f:cv2.imread(os.path.join(M.TEX,f),-1).astype(np.float32)
    def samp(im,tile,ox,oz): n=im.shape[0]; return cv2.remap(im,(((X+ox)/tile*n)%(n-1)).astype(np.float32),(((1-(Z+oz)/tile)*n)%(n-1)).astype(np.float32),cv2.INTER_CUBIC)
    N=lambda f,o,sd,q=p:fb(q,f,o,sd).reshape(nx,nz)
    H=samp(T('pl_h.png'),2.4,1.31,.52)/65535*14; a=samp(T('pl_a.png'),2.4,1.31,.52)/255.; cav,stw,alb=a[...,0],a[...,1],a[...,2]
    fine=N(420.,3,5); H=gf(H,.9)*.85+.05*fine+1.8*N(5.,3,7); 
    # brushed on: long shallow curved strokes, each with fine bristle lines
    th=.35+1.1*N(1.5,2,9); u=X*np.cos(th)+Z*np.sin(th); v=-X*np.sin(th)+Z*np.cos(th); q=np.c_[(u*5).ravel(),(v*0).ravel(),(v*75).ravel()]; H+=.55*fb(q,1.,3,12).reshape(nx,nz)*np.clip(1.2+2*N(3.,2,14),0,1)
    L=N(3.0,6,21)+.9*np.exp(-(((X-.30)/.17)**2+((Z-.13)/.10)**2))-.56; gone=g.sstep(-.004,.012,L); lay=g.sstep(-.085,-.078,L+.02*N(30.,3,3))*(1-gone); H-=3.2*lay
    rb=samp(T('rb_h.png'),3.,.4,1.7)/65535*60; rc=samp(T('rb_a.png'),3.,.4,1.7)[...,::-1]/255.; Hr=rb-60+.5*N(60.,4,31)+.10*fine; Hz=H*(1-gone)+Hr*gone; Hz=np.where(gone>.5,gf(Hz,.7),Hz)
    lin=lambda c:np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4); B=lambda s_:lin(np.array(M.lin(s_)[:3])**(1/2.2)) ; e=lambda s_:np.array(M.lin(s_)[:3])
    k=np.clip(.5+N(1.6,4,41),0,1)[...,None]; C=e('#bd9559')*(1-k)+e('#d8b982')*k; C=C*(np.clip((alb-.5)*2.2+1+.10*fine,.45,1.7))[...,None]; t=(stw*.85)[...,None]; C=C*(1-t)+e('#ecd9a0')*t; t=(np.clip(cav,0,1)*.65)[...,None]; C=C*(1-t)+e('#4b3922')*t; t=(lay*.55)[...,None]; C=C*(1-t)+C*.70*t; C=C*(1-gone[...,None])+lin(rc)*1.05*gone[...,None]
    V=np.c_[X.ravel(),-(Hz/1000).ravel(),Z.ravel()]; F=g.grid_faces(nx,nz); b=M.NB('macro'); mt=b.out(b.bsdf(b.att('col',True),.92,None,.12),'#b59768'); g.mesh('macro',V,F,{'col':np.clip(C,0,1).reshape(-1,3)},mt)
    # chopped straw that stands proud of the wall, a few ends curling out
    r=np.random.default_rng(8); n=520; i=r.integers(30,nx-30,n); j=r.integers(30,nz-30,n); ok=gone[i,j]<.02; i,j=i[ok],j[ok]; n=len(i); P=V.reshape(nx,nz,3)[i,j]; a_=r.uniform(0,6.28,n); l=np.clip(r.gamma(3.,.006,n),.005,.045); o=np.where(r.random(n)<.35,r.uniform(.10,.5,n),r.uniform(-.02,.05,n)); D=np.c_[np.cos(a_),-o,np.sin(a_)]*l[:,None]
    V,F,At=g2.sticks(P+[0,-.0002,0]-D*[.5,-.25,.5],P+[0,-.0009,0]+D*[.5,1,.5],r.uniform(.0004,.0011,n),4,6,.05); g.mesh('macrostraw',V,F,At,M.straw('macstraw','#b0904f','#ead9a6'))
