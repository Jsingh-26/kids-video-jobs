"""The town outside the window. Run by scene.py inside its own namespace, only for cameras that can see it."""
W=lambda s,j=0.:(.1-.58*s+j*.8146,-16+.8146*s+j*.58); thW=rad(125.45); E=lambda s,j=0.:(6.9-.2487*s-j*.9686,-1.2-.9686*s+j*.2487); thE=rad(-104.4)   # the two long sides of the square: s along the wall, j out into the square
bite=[(3.2,4.4,-1,.8,2.95,4),(2.9,3.4,-1,.6,3.08,4),(4.2,4.9,-1,.5,3.1,4)] if QUAKE else []
house('A',W(0,0),thW,4.6,3.6,1,[(1.0,.05,.92,1.85,'d'),(2.6,1.1,.72,.65,'w')],11,spouts=(3.9,))
house('A2',(*W(2.35,-.35),2.78),thW,2.3,3.0,1,[(.45,.72,1.35,1.15,'w')],31,spouts=(.5,))

house('B',W(4.6,-.6),thW,4.8,5.5,2,[(.7,1.5,.5,.5,'w'),(2.2,.05,.95,1.85,'d'),(3.7,1.5,.5,.5,'w'),(.6,3.6,1.5,1.2,'w'),(2.7,3.6,1.3,1.2,'wl')],12,quo=(1,0),spouts=(2.4,))
house('C',W(9.4,-.1),thW,4.7,5.,2,[(1.2,1.5,.5,.5,'w'),(3.2,1.45,.5,.5,'w'),(.7,3.6,1.3,1.2,'w'),(2.8,3.65,1.1,1.1,'w')],13,vox=.045,spouts=(1.,),mat=clay2)
house('D',E(0,-.1),thE,4.4,5.,2,[(.8,1.5,.5,.5,'w'),(2.4,.05,.95,1.85,'d'),(.7,3.6,1.4,1.2,'w'),(2.7,3.65,1.,1.1,'w')],14,vox=.045,spouts=(3.8,))
house('E3',E(4.4,.25),thE,4.8,5.,3,[(.9,.05,.95,1.85,'d'),(2.4,1.3,.7,.6,'w'),(3.8,1.5,.5,.5,'w'),(.6,3.6,1.4,1.2,'w'),(2.6,3.6,1.7,1.2,'w'),(1.0,6.85,1.3,1.1,'w'),(3.2,6.9,.8,.9,'w')],15,quo=(1,1),bands=(5.8,),spouts=(2.3,),mat=clay2)
house('F',E(9.2,-.2),thE,5.9,4.2,1,[(.8,1.45,.5,.5,'w'),(2.0,.05,.95,1.85,'d'),(3.5,1.25,.75,.62,'w')],16,spouts=(4.9,),sub=bite)
house('F2',(*E(9.3,-.5),2.78),thE,2.5,3.0,1,[(.5,.72,1.4,1.15,'w')],32,spouts=(2.1,))
SW,SE=rad(94),rad(-86); 
def ws(nm,t0,t1,j,d,n,ops,seed,**k): x,y=AX(t1,-1.05-j); house(nm,(x,y,float(G(x,(-16-(t0+t1)/2)))),SW,t1-t0,d,n,ops,seed,**k)
def es(nm,t0,t1,j,d,n,ops,seed,**k): x,y=AX(t0,1.05+j); house(nm,(x,y,float(G(x,(-16-(t0+t1)/2)))),SE,t1-t0,d,n,ops,seed,**k)
ws('W1',.05,5.4,0,3.2,1,[(.8,1.5,.5,.5,'w'),(2.2,1.3,.7,.62,'w'),(3.7,.02,.9,1.85,'d')],21,vox=.03,spouts=(2.9,))
ws('W2',5.4,10.6,.5,2.4,1,[(1.0,1.45,.55,.5,'w'),(2.6,.02,.92,1.85,'d')],22,spouts=(1.6,),mat=clay2)
ws('W2b',5.6,10.3,2.7,3.6,2,[(.8,3.8,1.3,1.1,'w'),(3.,3.75,1.2,1.1,'w')],29)
ws('W3',10.6,16.5,.05,4.,1,[(.8,1.5,.5,.5,'w'),(4.,.02,.9,1.85,'d')],23,vox=.045,spouts=(3.,))
ws('W4',16.5,22,.6,4.,1,[(2.,1.5,.5,.5,'w')],24,vox=.05)
es('X1',.6,5.2,.12,4.,1,[(.9,1.4,.55,.55,'w'),(2.6,.02,.92,1.85,'d')],25,vox=.03,spouts=(1.9,))
es('X2',5.2,10.8,.55,2.9,2,[(.7,.02,.9,1.85,'d'),(2.9,1.3,.72,.62,'w'),(4.4,1.5,.5,.5,'w'),(.7,3.6,1.5,1.2,'w'),(3.3,3.6,1.3,1.2,'w')],26,spouts=(2.7,))
es('X3',10.8,16.,.35,2.6,2,[(1.6,1.5,.5,.5,'w'),(3.2,.02,.9,1.85,'d'),(1.,3.6,1.3,1.2,'w')],27,vox=.045,spouts=(4.4,),mat=clay2)
es('X4',16.,21,.5,4.,1,[(1.,1.5,.5,.5,'w'),(3.,.02,.9,1.85,'d')],28,vox=.05)
house('end',(6.2,-41.,float(G(3,-41))),rad(172),6.4,4.,1,[(1.2,1.4,.55,.55,'w'),(3.4,.02,.9,1.85,'d')],33,vox=.06)
# low roofs down the slope
r=np.random.default_rng(91); far=[]
for i in range(95):
    x,y=r.uniform(-34,38),-r.uniform(27,88); 
    if abs(x-2.9-(1.35+.07*(-16-y)))<4.9 or (y>-42 and -6.5<x-2.9-(1.35+.07*(-16-y))<9.5): continue
    if any(abs(x-u)<6.2 and abs(y-v)<6. for u,v in far): continue
    far.append((x,y)); n=2 if r.random()<(.62 if y<-46 else .12) else 1; w_=r.uniform(4,7.5); o=[(r.uniform(.5,1.4),1.4,.55,.55,'w'),(2.4,.02,.9,1.8,'d')]+([(.7,3.6,1.3,1.2,'w'),(2.6,3.6,1.2,1.2,'w')] if n==2 else [])
    house(f'far{i}',(x,y,float(G(x,y))-.15),rad(180+r.normal(0,14)),w_,r.uniform(3.5,5.5),n,o,100+i,vox=.09,mat=clay if i%2 else clay2,detail=False)
for i,(x,y,t,w_,n) in enumerate(((-13.4,1.2,0,5.6,2),(-15.5,-6.5,60,5.5,1),(9.2,6.5,0,5.,2),(12.2,3.,8,5.5,1),(-3,10.5,4,6,2),(3.5,11.5,-5,5.5,1),(-10,9.,3,5.5,2),(-12.4,-9.2,86,6.6,2),(-11.6,-1.9,80,3.4,1),(-17.5,-4.5,92,6,2),(-18,3.,40,6,2))): house(f'bk{i}',(x,y,float(G(x,y))),rad(t),w_,4.5,n,[(.9,1.5,.5,.5,'w'),(2.4,.05,.95,1.85,'d')]+([(1.,3.6,1.3,1.2,'w'),(3.1,3.6,1.2,1.2,'w')] if n==2 else []),60+i,vox=.055 if i in(0,2,7,8) and a.cam=='square' else .09,detail=i in(0,2,7,8) and a.cam=='square')
None if TODAY else props()
# ------------------------------------------------------------------ paving, earth, terraces, sea
def inside(q):
    x,y=q.T; k=(-y-1)/15.; sq=(y>-17)&(y<1.4)&(x>-.35-.712*(y+16))&(x<7.3-.2568*(-y-1.2)); al=(y>-4.6)&(y<.6)&(x<-5)&(x>-11); t=-16-y; ax=np.abs(x-(1.35+.07*t)); return sq|al|((t>-1.5)&(t<23)&(ax<1.9))
Gq=lambda q:G(q[:,0],q[:,1])
for y0,y1,rs in {'window':((-24,1.5,.028),(-39,-24,.045)),'sill':((-39,1.5,.045),),'square':((-17.4,1.5,.02),(-39,-17.4,.06)),'facade':((-12,1.5,.022),(-39,-12,.09)),'street':((-24,-13,.016),(-39,-24,.03),(-13,1.5,.06))}[a.cam]:
    V,F,At=g.cached(('pave6',y0,y1,rs),lambda:g.paving((-11,7.7,-39,1.5),rs,lambda q:inside(q)&(q[:,1]>y0-rs)&(q[:,1]<=y1+rs),Gq))
    q=V[:,:2]; p3=np.c_[q,q[:,0]*0]; h=V[:,2]-Gq(q); fd=g3.footdist(q,HOUSES); bank=(.075*np.exp(-fd/.17)+.02*np.exp(-fd/.6))*(.55+.9*np.clip(fb(p3,.9,3,58)+.4,0,1)); fil=bank-.009+.030*np.clip(fb(p3,.42,4,51)+.12,-.35,.6)+.007*fb(p3,2.6,4,52)+.0022*fb(p3,14.,3,53); nh=np.maximum(h,fil); At=dict(At); At['stone']=(At['stone']*np.clip((h-fil)/.007,0,1)).astype(np.float32); V=np.c_[q,Gq(q)+nh+.018*fb(p3,.5,2,54)]; g.mesh('paving',V,F,At,M_pave)
rough=lambda q:Gq(q)-.10+.10*g.fbm(np.c_[q,q[:,0]*0],.12,5,3)*np.clip((-q[:,1]-36)/12,0,1)*3+.10*np.maximum(q[:,1]-9,0)*(1+.35*g.fbm(np.c_[q,q[:,0]*0],.02,3,9))
terr=lambda q:rough(q)
V,F,At=g.hfield((-140,140,-232,150),1.1,terr); g.mesh('land',V,F,At,M.earth('land','#7c6a45','#b49c6e',ASH*.7))
V=np.array([[-60000,-60000,-18.],[60000,-60000,-18],[60000,400,-18],[-60000,400,-18]]); g.mesh('sea',V,np.array([[0,1,2,3]]),{},M.sea('#123c5c'),smooth=False)
# shrubs, a few olives beyond the roofs
lv=[g.mesh(f'leaf{i}',np.array([[0,0,0],[.35,.09,.03],[.7,.07,.05],[1,0,0],[.7,-.07,.05],[.35,-.09,.03]])*[1,1.2,1],np.array([[0,1,5,-1],[1,2,4,5],[2,3,4,-1]]),{},M.leaf(),smooth=False) for i in range(1)]
def tree(x,y,h,seed,n=5200,ls=.085):
    r=np.random.default_rng(seed); z=float(G(x,y))-.1; P=[]; tips=[]
    P.append(g.tube([(0,0,0),(.08*h,.03*h,.16*h),(.04*h,-.03*h,.34*h)],[.05*h,.036*h,.03*h],12,1,seed))
    for i in range(9): a_=i*2.4; e=np.array([math.cos(a_)*r.uniform(.2,.42)*h,math.sin(a_)*r.uniform(.2,.42)*h,r.uniform(.6,.98)*h]); P.append(g.tube([(.04*h,-.03*h,.32*h),tuple(e*.55+[0,0,.12*h]),tuple(e)],[.022*h,.013*h,.004*h],8,1,seed+i)); tips+=[e,e*.75+[0,0,.1*h]]
    V,F,At=g.join(P); g.mesh('trunk',V+[x,y,z],F,At,wood); c=np.array(tips)[r.integers(0,len(tips),n)]; d=r.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); p=c+d*(r.random((n,1))**.45)*h*[.17,.17,.12]
    g.scatter(f'lf{seed}',p+[x,y,z],r.uniform(.6,1.25,n)*ls,r.uniform(-3.1,3.1,(n,3)),lv,seed)
for x,y,h,s in((7.4,-23.5,3.9,1),(9.6,-27,3.4,2),(-6.9,-25,3.5,3),(-9,-34,3.2,4),(12.5,-33,3.4,5)): tree(x,y,h,s,ls=.085 if s<4 else .12)
fl=[g.mesh('figleaf',np.array([[0,0,0],[.25,.18,.02],[.32,.42,-.02],[.5,.22,.03],[.62,.40,-.03],[.72,.16,.02],[1,0,-.05],[.72,-.16,.02],[.62,-.40,-.03],[.5,-.22,.03],[.32,-.42,-.02],[.25,-.18,.02]]),np.array([[0,1,3,5],[1,2,3,-1],[3,4,5,-1],[5,6,7,0],[0,7,9,11],[7,8,9,-1],[9,10,11,-1]]),{},M.leaf('figl','#46582c','#7d8c45'),smooth=False)]
def fig(x,y,h,seed,n=620):
    r=np.random.default_rng(seed); z=float(G(x,y))-.05; P=[]; tp=[]
    for i in range(6): a_=i*1.05+r.normal(0,.2); e=np.array([math.cos(a_)*r.uniform(.25,.5)*h,math.sin(a_)*r.uniform(.12,.3)*h,r.uniform(.55,1.)*h]); P.append(g.tube([(0,0,0),tuple(e*[.35,.35,.4]+[0,0,.03]),tuple(e*[.75,.75,.75]),tuple(e)],[.032*h,.022*h,.013*h,.006*h],9,1,seed+i)); tp+=[e,e*.8,e*.62+[0,0,.05*h]]
    V,F,At=g.join(P); g.mesh('figtrunk',V+[x,y,z],F,At,woodp); c=np.array(tp)[r.integers(0,len(tp),n)]; d=r.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); p=c+d*r.random((n,1))**.5*.17*h; g.scatter(f'fg{seed}',p+[x,y,z],r.uniform(.6,1.25,n)*.17,np.c_[r.uniform(-.9,.9,(n,2)),r.uniform(-3.1,3.1,n)],fl,seed)
if not TODAY and a.cam in('square','facade'): fig(6.15,.15,2.5,21)
fl[0].location=(0,0,-60); lv[0].hide_render=False; lv[0].location=(0,0,-60)
rocks=[]
def getrocks():
    if not rocks:
        for i in range(9): V,F,At=g.rock(50+i,3,.7); At['rnd']=np.full(len(V),(i*.37)%1,np.float32); o=g.mesh(f'rock{i}',V,F,At,rub,loc=(0,0,-70)); rocks.append(o)
    return rocks
# loose grit and small stones along the walls in every state
q=np.stack([r.uniform(-8,7,5200),r.uniform(-38,1,5200)],1); q=q[inside(q)]; keep=g.fbm(np.c_[q,q[:,0]*0],.7,3,44)>.12; q=q[keep]; g.scatter('grit',np.c_[q,Gq(q)-.004],r.gamma(2.,.013,len(q))+.008,r.uniform(-3,3,(len(q),3)),getrocks(),5)
bxf={'window':(-9,8,-24,0),'sill':(-6,6,-20,0),'square':(-10,8,-14,2),'facade':(-9,8,-12,2),'street':(-4,7,-38,-13)}[a.cam]
if not PUM:
    q=g3.footpoints(HOUSES,bxf,150 if not TODAY else 60,.10,61); s_=np.clip(np.random.default_rng(62).lognormal(-4.15,.62,len(q)),.006,.085); fz=lambda q:Gq(q)+(.075*np.exp(-g3.footdist(q,HOUSES)/.17))*.8
    g.scatter('foot',np.c_[q,fz(q)+s_*.12],s_,np.random.default_rng(63).uniform(-3,3,(len(q),3)),getrocks(),64)
    q=g3.footpoints(HOUSES,bxf,2.2,.05,65); V,F,At=g3.tufts(q,fz(q),66,.17); g.mesh('tufts',V,F,At,M.straw('grass','#6f6a3c','#bfae72'))
# ------------------------------------------------------------------ after the earthquake
HE=[(*E(11.7,.8),1.55,1.1),(*W(2.9,.8),1.5,1.05),(*E(5.2,.75),1.3,.9),(*W(9.,.8),1.4,1.05),(-5.5,-3.4,1.25,.85)]
def heap_h(q):
    z=np.zeros(len(q))
    for x,y,rr,h in HE: d=np.hypot(q[:,0]-x,q[:,1]-y)/rr; z=np.maximum(z,h*np.clip(1-d,0,1)**.85*(1+.0*d))
    return z
if QUAKE and not TODAY and not PUM:         # what fell and has not been swept yet, only at the edges
    q=g3.footpoints(HOUSES,bxf,34,.30,71); rk=np.random.default_rng(72); kp=(fb(np.c_[q,q[:,0]*0],.45,3,73)>.0)|(rk.random(len(q))<.12); q=q[kp]; s_=np.clip(rk.lognormal(-2.45,.55,len(q)),.03,.34); big=rk.random(len(q))<.06; s_=np.where(big,rk.uniform(.22,.38,len(q)),s_); rt=np.c_[rk.uniform(-.7,.7,(len(q),2)),rk.uniform(-3,3,len(q))]; pbm=M.stone('plast',['#cbb489','#b79c70','#ddcaa4','#c2aa80'],0.,sc=2.,bk=.12); plb=[]
    for i in range(6): V,F,At=g.rock(150+i,3,.42); At['rnd']=np.full(len(V),(i*.37)%1,np.float32); plb.append(g.mesh(f'rockp{i}',V,F,At,pbm,loc=(0,0,-72)))
    pk=rk.random(len(q))<.45; g.scatter('fallen',np.c_[q,Gq(q)+.02+s_*.2][~pk],s_[~pk],rt[~pk],getrocks(),74); g.scatter('fallenp',np.c_[q,Gq(q)+.02+s_*.15][pk],s_[pk],rt[pk],plb,75); n=2600; q=q[rk.integers(0,len(q),n)]+rk.normal(0,.12,(n,2)); s_=np.clip(rk.lognormal(-4.1,.5,n),.008,.05); g.scatter('crumbs',np.c_[q,Gq(q)+.012+s_*.1],s_,rk.uniform(-3,3,(n,3)),plb,76)
if QUAKE and not TODAY:
    if PUM:
        pbm=M.stone('plast',['#cbb489','#b79c70','#ddcaa4','#c2aa80'],0.,sc=2.,bk=.12); plb=[]
        for i in range(6): V,F,At=g.rock(150+i,3,.42); At['rnd']=np.full(len(V),(i*.37)%1,np.float32); plb.append(g.mesh(f'rockp{i}',V,F,At,pbm,loc=(0,0,-72)))
    for k,(x,y,rr,h) in enumerate(HE):
        hf=lambda q:Gq(q)-.03+heap_h(q)*.96+.08*g.fbm(np.c_[q,q[:,0]*0],3.,4,6)*(heap_h(q)>.02); V,F,At=g.hfield((x-rr*1.1,x+rr*1.1,y-rr*1.1,y+rr*1.1),.03,hf,lambda q,z:heap_h(q)>.012); g.mesh('heap',V,F,At,M.earth(f'heapm{k}','#a88f68','#dcc596',ASH*.6))
        rk=np.random.default_rng(300+k); n=1500; t=rk.uniform(0,6.283,n); d=np.sqrt(rk.random(n))*rr*.98; q=np.stack([x+d*np.cos(t),y+d*np.sin(t)],1); s=np.clip(rk.lognormal(-2.0,.55,n),.04,.42); s*=np.where(d>rr*.8,.6,1.); o=np.argsort(-s)
        fl_=rk.random(n)<.50; g.scatter(f'hq{k}',np.c_[q[fl_],(Gq(q)+heap_h(q)*.93+s*.12)[fl_]],s[fl_]*.8,rk.uniform(-3.1,3.1,(fl_.sum(),3)),plb,k+40); q=q[~fl_];s=s[~fl_];n=len(q); g.scatter(f'hp{k}',np.c_[q,Gq(q)+heap_h(q)*.93+s*.12],s,rk.uniform(-3.1,3.1,(n,3)),getrocks(),k)
        P=[]
        for i in range(9): t=rk.uniform(0,6.28); u=rk.uniform(.1,.6)*rr; b=g.rbox((rk.uniform(.4,.62),rk.uniform(.26,.36),rk.uniform(.2,.28)),.03,11,400+k*9+i,.02); V=g.rot(g.rrot(b[0],rk,.5),'z',t); p=np.array([[x+u*math.cos(t),y+u*math.sin(t)]]); P.append((V+[p[0,0],p[0,1],float(Gq(p)[0]+heap_h(p)[0])+.06],b[1],b[2]))
        V,F,At=g.join(P); g.mesh('hblk',V,F,At,tuff)
        t=[.9,2.3,1.8,.6,2.][k]; V,F,At=g2.log((x-math.cos(t)*1.15,y-math.sin(t)*1.15,.10+float(G(x,y))),(x+math.cos(t)*.95,y+math.sin(t)*.95,h+.30+float(G(x,y))),.14,500+k,.15); g.mesh('hbm',V,F,At,woodp)
    if a.beds=='on':       # beds carried out into the open and stacked
        def bd(i,x,y,z,th,tx=0.,ty=0.):
            f,c=g2.bed2(60+i); m=lambda V:g.rotz(g.rot(g.rot(V-[.87,.37,0],'x',tx),'y',ty),th)+[x,y,z+float(G(x,y))]; g.mesh('bed',m(f[0]),f[1],f[2],woodp); g.mesh('cord',m(c[0]),c[1],c[2],cord)
        bd(1,.62,-13.75,.0,.32); bd(2,.66,-13.72,.49,.24,.03,.02); bd(3,.6,-13.78,.98,.42,-.10,-.05); bd(4,1.62,-13.35,.42,1.95,1.12)
        V,F,At=g2.reedmat(.70,1.5,77,.03,.006,.0145); g.mesh('bedmat',g.rotz(g.rot(g.rotz(V-[.35,.75,0],1.5708),'x',-.10),.42)+[.6,-13.78,.98+.43+float(G(.6,-13.78))],F,At,reed)
# ------------------------------------------------------------------ pumice
def pz(q): z=np.c_[q,q[:,0]*0]; return Gq(q)+.47+.10*g.fbm(z,.45,3,21)+.028*g.fbm(z,2.4,4,22)+np.maximum(heap_h(q)*.72-.12,0)+.30*np.exp(-(g3.footdist(q,HOUSES)/.42)**1.3)*(.55+.8*np.clip(g.fbm(z,.8,3,29)+.35,0,1))
if PUM:
    pm=M.pumice(bk=.0025); pb=M.pumice_bed(); PR=[]
    for i in range(6): V,F,At=g.rock(80+i,3,.85,.16); PR.append(g.mesh(f'pum{i}',V,F,At,pm,loc=(0,0,-80)))
    V,F,At=g.cached('pumf4',lambda:g.hfield((-11,7,-40,1.5),.035,pz,lambda q,z:inside(q))); V=V.copy(); V[:,2]+=.012*fb(V,16,3,5); g.mesh('pumice',V,F,At,pb); V2=V
    V,F,At=g.hfield((-140,140,-232,-26),.9,lambda q:terr(q)+.45+.25*fb(np.c_[q,q[:,0]*0],.2,4,3)); g.mesh('pumland',V,F,At,pb)
    rk=np.random.default_rng(8); n=52000; idx=rk.integers(0,len(V2),n); s_=np.clip(rk.lognormal(-3.75,.55,n),.01,.11); g.scatter('ps',V2[idx]+np.c_[rk.uniform(-.015,.015,(n,2)),s_*.12],s_,rk.uniform(-3.1,3.1,(n,3)),PR,4)
    # everything that looks up carries 3 to 10 cm: ray-cast the finished town from above and lay a pillow on it
    hid=[o for o in bpy.data.objects if o.name.startswith(('lf','fg','trunk','figt','leaf','figl','rock','pum'))]
    for o in hid:
        if not o.name.startswith(('pumice','pumland')): o.hide_viewport=True
    bpy.context.view_layer.update(); t1=time.time(); DR=[]
    for bx,rs,T in({'window':((-8.5,9,-24,-.02),.045,.075),'sill':((-6,6,-20,-.02),.06,.07),'square':((-8.5,8.5,-12.5,1.2),.032,.07),'street':((-4,7,-38,-13),.035,.07),'facade':((-7,8,-12,1.2),.035,.07)}[a.cam],((-30,34,-80,-24),.17,.12)): DR.append((g2.drape(S,bx,rs,T,lambda q:np.where(inside(q),pz(q),-9),seed=int(rs*100)),rs))
    print('DRAPE',round(time.time()-t1),'s'); 
    for o in hid: o.hide_viewport=False
    for k,((V,F),rs) in enumerate(DR):
        g.mesh('drape',V,F,{},pb)
        if k==0: n=26000; idx=F[rk.integers(0,len(F),n),0]; s_=np.clip(rk.lognormal(-4.0,.5,n),.008,.06); g.scatter('dr',V[idx]+np.c_[rk.uniform(-rs/2,rs/2,(n,2)),s_*.1],s_,rk.uniform(-3,3,(n,3)),PR,77)
    n=240; q=np.c_[rk.uniform(-.95,.95,n),.02+.46*rk.random(n)**1.5]; s_=np.clip(rk.lognormal(-4.85,.45,n),.003,.016); ps=M.pumice('pumsill','#cfc6b6','#f1eadc',.0008); PS=[]
    for i in range(6): V,F,At=g.rock(80+i,3,.85,.12); PS.append(g.mesh(f'pums{i}',V,F,At,ps,loc=(0,0,-82)))
    g.scatter('ss',np.c_[q,3.614+s_*.3],s_,rk.uniform(-3,3,(n,3)),PS,9)
    if not a.nofall:                                        # falling pumice: round lumps, several fall speeds, a streak about as long as they are wide
        RK=[g.rock(80+i,2,.98,.10) for i in range(6)]; mf=M.pumice('pfall','#e2d9c9','#fbf6ec',.002); near=(-.35,-2.6) if INSIDE else (p_cam[1]+.6,p_cam[1]+3)
        for k,(y0,y1,n,sm,sp) in enumerate(((near[0],near[1],90,-4.1,.030),(near[0],near[1],90,-3.9,.045),(-2.6,-9,520,-3.75,.04),(-2.6,-9,420,-3.6,.06),(-9,-22,1500,-3.45,.05),(-9,-22,1200,-3.35,.075))):
            q=np.c_[rk.uniform(-8,8,n)*(.3 if k<2 and INSIDE else 1),rk.uniform(min(y0,y1),max(y0,y1),n),rk.uniform(0,9,n) if k>1 else rk.uniform(2.6,5.6,n) if INSIDE else rk.uniform(.8,6,n)]; s_=np.clip(rk.lognormal(sm,.4,n),.008,.055); P=[]
            for i in range(n): V,F,_=RK[i%6]; P.append((g.rrot(V,rk)*s_[i]+q[i],F,{}))
            V,F,At=g.join(P); o=g.mesh('fall',V,F,{},mf); o.location=(-sp*.1,0,sp); o.keyframe_insert('location',frame=0); o.location=(sp*.1,0,-sp); o.keyframe_insert('location',frame=2)
        S.render.use_motion_blur=True; S.render.motion_blur_shutter=.5

# ------------------------------------------------------------------ today: excavated, brushed, under a slim roof of steel and timber slats
if TODAY:
    steel=M.NB('steel'); steel=steel.out(steel.bsdf('#8d9093',.45,None,.5,Metallic=.6)); slat=M.wood('slat','#a98d66','#d2b98f'); rk=np.random.default_rng(6)
    def bx(x0,x1,y0,y1,z0,z1): V=np.array([[x,y,z] for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)],float); return V,np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]),{'tc':np.c_[V[:,0]*1.+rk.uniform(0,9),V[:,1]*0+rk.uniform(0,9),V[:,2]*2].astype(np.float32),'rnd':np.full(8,rk.random(),np.float32)}
    zr=lambda y:7.15+.018*(y+14); P=[]
    for y in np.arange(-37,4,.30): P.append(bx(-17,18,y,y+.15,zr(y),zr(y)+.05))
    V,F,At=g.join(P); g.mesh('slats',V,F,At,slat,smooth=False); P=[]
    for y in np.arange(-36,4,4.6): P+=[bx(-17,18,y-.06,y+.06,zr(y)-.42,zr(y)-.02),bx(-17,18,y-.10,y+.10,zr(y)-.44,zr(y)-.42),bx(-17,18,y-.10,y+.10,zr(y)-.04,zr(y)-.02)]
    for x in np.arange(-15,18,5.5): P+=[bx(x-.05,x+.05,-37,3.5,6.45,6.57)]
    for x,y in((-6.8,-13.),(4.2,-12.4),(-1.35,-20.2),(6.2,-24.),(-7,-27),(3.95,-31)): z=float(G(x,y))-.1; V,F,_=g.lathe([(.0,0),(.09,0),(.09,.02),(.075,.04),(.075,10.6),(0,10.6)],28,.0,1,20); P.append((V*[1,1,(zr(y)-z)/10.6]+[x,y,z],F,{})); P.append(bx(x-.18,x+.18,y-.18,y+.18,z,z+.12))
    V,F,At=g.join(P); g.mesh('steelroof',V,F,At,steel,smooth=False)
    P=[]; Q=[]                                             # a visitor walkway down the square
    for i,y in enumerate(np.arange(-24,-4,.16)): x=.9+.02*(-y-10); P.append(bx(x-.6,x+.6,y,y+.145,float(G(x,y))+.40,float(G(x,y))+.44))
    for y in np.arange(-24,-4,2.): 
        for sd in(-1,1): x=.9+.02*(-y-10)+sd*.6; z=float(G(x,y)); Q.append(bx(x-.02,x+.02,y-.02,y+.02,z,z+1.4))
    for sd in(-1,1):
        for h in(1.40,.95): Q.append(g.tube([(.9+.02*(-y-10)+sd*.6,y,float(G(1.,y))+h) for y in(-24,-18,-14,-9,-4)],.016,8,1,1)[:2]+({},))
    V,F,At=g.join(P); g.mesh('walk',V,F,At,slat,smooth=False); V,F,At=g.join(Q); g.mesh('rail',V,F,At,steel,smooth=False)
    # supports in the window: two screw props with plates and a timber packing piece; a soft brush left on the sill
    P=[]
    for x in(-.72,.70):
        P+=[(g.lathe([(0,3.63),(.024,3.63),(.024,4.25),(.019,4.25),(.019,4.71),(0,4.71)],24,0.,1,30)[0]+[x,.10,0],g.grid_faces(30,24,wv=True)[:,::-1],{}),bx(x-.06,x+.06,.04,.16,3.615,3.628),bx(x-.06,x+.06,.04,.16,4.705,4.72),(g.lathe([(0,4.22),(.034,4.22),(.034,4.27),(0,4.27)],24,0.,1,10)[0]+[x,.10,0],g.grid_faces(10,24,wv=True)[:,::-1],{})]
    V,F,At=g.join(P); g.mesh('props',V,F,At,steel); V,F,At=bx(-.98,.98,.03,.17,4.72,4.76); g.mesh('pack',V,F,At,slat,smooth=False)
    hd=g.lathe([(0,0),(.008,0),(.011,.03),(.008,.09),(.012,.13),(.013,.15),(0,.15)],20,.02,1,30); hd=(g.rot(hd[0],'x',1.5708)*[1.5,1,.8],hd[1],{**hd[2],'tc':hd[0][:,[2,0,1]].astype(np.float32)}); n=500; a_=rk.uniform(-1,1,n); br=g2.sticks(np.c_[a_*.017,np.full(n,.0),rk.uniform(-.006,.006,n)],np.c_[a_*.028,np.full(n,.062)+rk.normal(0,.003,n),rk.uniform(-.010,.004,n)],.0006,3,4,.04)
    m_=lambda V:g.rotz(V,2.2)+[-.28,.40,3.628]; g.mesh('brush',m_(hd[0]),hd[1],hd[2],slat); g.mesh('bristle',m_(br[0]),br[1],br[2],reed)
