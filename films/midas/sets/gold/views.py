"""Pass 3 cameras: crumbs, seat, door, apple, potato, and the looser bunch of grapes."""
import bpy, math, numpy as np
from util import *; import room, things, mats, bread, dress, oldwood
from gold import Gild, gild
from scipy.spatial import cKDTree
J=lambda n: bpy.data.objects.get(n)
def hide(*names):
    for k in names:
        if J(k): bpy.data.objects.remove(J(k))
def reglow(name,k,top=(1.,.95,.86),low=(1.,.86,.62),z=(-.8,1.6)):
    """repaint an opening as plain light: no garden to read, only a soft change of warmth with height"""
    m=bpy.data.materials[name]; n=mat(name+'_w'); s=n.sep(mats.P(n))[2]; n.end(n.n('Emission',{'Color':n.mix(n.map(s,*z),(*low,1),(*top,1)),'Strength':k})); n.m.cycles.emission_sampling='NONE'
    for o in bpy.data.objects:
        if o.type=='MESH':
            for i,x in enumerate(o.data.materials):
                if x==m: o.data.materials[i]=n.m
def linen(O,feet,dust=.2): room.build(O); room.table(0); things.CL=room.cloth(0,feet); dress.boards_old(dust=dust)
def crumbs(O,q):
    """the torn piece and its crumbs very close, on the ochre cloth, sun from the far left"""
    O.setdefault('ev','.25'); dress.loaf(O,q); hide('flag'); J('chunk').location.z=.0022; dress.sun((3.1,-1.25,-1.10),float(O.get('sun',7.0)),angle=1.2); bpy.data.objects['bounce'].data.energy*=1.5
# ------------------------------------------------------------ grapes, second bunch
def grapes(at,yaw,g,q=1.):
    """berries of very different size on a stalk with side branches; soft dents, gaps through which the stalk shows"""
    r=np.random.default_rng(23); A0=np.array([.098,.004,.034]); ax=lambda s: np.stack([.095-.205*s,.010*np.sin(s*4.4)+.004,.036+.010*np.exp(-((s-.10)/.16)**2)-.018*s],-1); P=[];Q=[];R=[];bran=[]
    for i,s in enumerate(np.r_[.10,.13,np.linspace(.20,.97,15)]):                            # side branches, longest near the shoulder
        a=i*2.4+.5; L=.034*(1-s)**.55+.007; b=ax(np.array(s)); d=np.array([-.25+.2*r.normal(),math.cos(a),.62*math.sin(a)+.12]); d/=np.linalg.norm(d); tip=b+d*L; bran.append((b,b+d*L*.5+[0,0,.003],tip)); n=int(round(3+7*(1-s)+r.uniform(-1,1.5)))
        for k in range(n): u=r.uniform(.35,1.05); o=r.normal(size=3); o-=d*(o@d)*.5; o/=np.linalg.norm(o); rad=float(np.clip(r.normal(.0089,.0014),.0056,.0114)) if r.random()>.10 else r.uniform(.0030,.0050); root=b+d*L*min(u,1.); P.append(root+o*(rad+.005)); Q.append(root); R.append(rad)
    P,Q,R=map(np.array,(P,Q,R)); n=len(P); home=P.copy(); bare=lambda p: np.exp(-(((p[:,0]-.066)/.020)**2+((p[:,1]+.012)/.018)**2+((p[:,2]-.052)/.016)**2))
    for it in range(500):
        P+=(home-P)*.010; P[:,2]-=.00030; w=bare(P); P[:,1]-=.0010*w; P[:,2]-=.0006*w; P[:,2]=np.maximum(P[:,2],R*.95); D=P[:,None]-P[None]; dd=np.linalg.norm(D,axis=2)+np.eye(n); o=np.maximum((R[:,None]+R[None])*.975-dd,0)*(1-np.eye(n)); P+=(D/dd[...,None]*o[...,None]).sum(1)*.42; P[:,2]=np.maximum(P[:,2],R*.95)
    b=Bag(); st=Bag(); u,f=things.ball(int(64*q),int(44*q)); pole=(1-u[:,2])/2; T=cKDTree(P)
    def berry(c,rad,stem,i):
        o=c-stem; o=o/np.linalg.norm(o)+r.normal(0,.18,3); o/=np.linalg.norm(o); M=np.stack([*np.linalg.svd(o[None])[2][1:],o],1); e=r.uniform(1.00,1.20); v=u*[1,r.uniform(.94,1.),e]*(1+.030*noise3(u+i*1.7,1.1,43))[:,None]; v=v*(1-.060*np.exp(-(1-pole)/.012))[:,None]; w=v@M.T
        for j in T.query_ball_point(c,rad+.0125):                                             # flattened a little where a neighbour presses
            dj=P[j]-c; L=np.linalg.norm(dj)
            if L>1e-5 and L<(rad+R[j])*1.02: dj/=L; k=w@dj; w=w-dj*np.maximum(k-.90,0)[:,None]*.75
        for k in range(int(r.integers(1,3))):                                                  # a thumb-sized soft dent
            dj=r.normal(size=3); dj/=np.linalg.norm(dj); k=w@dj; w=w-dj*(r.uniform(.05,.13)*np.exp(-((1-np.clip(k,-1,1))/r.uniform(.05,.12))))[:,None]
        if i%9==4: a=np.arctan2(u[:,1],u[:,0]); w=w*(1-.050*np.abs(np.sin(a*4.5+2*noise3(u,1.5,44)))**.7*np.exp(-((1-pole)/.32)**2))[:,None]          # a few starting to shrivel round the stalk
        b.add(things.place(w*rad+c,at,yaw),f,gid=r.random(),pole=pole); return o,e
    for i in range(n):
        o,e=berry(P[i],R[i],Q[i],i); a0=P[i]-o*R[i]*e*.93; c=bez([a0,a0-o*.0040,(a0-o*.004)*.4+Q[i]*.6,Q[i]],12); vv,ff,_=tube(c,np.interp(np.linspace(0,1,12),[0,.10,.25,1],[.0019,.0014,.0008,.0010]),8,cap=False); st.add(things.place(vv,at,yaw),ff)
    for a,m,t in bran: c=bez([a,m,t],20); vv,ff,_=tube(c,np.linspace(.0018,.0010,20)*(1+.25*noise3(c,240,46)),9,cap=False); st.add(things.place(vv,at,yaw),ff)
    s=np.linspace(-.06,.96,70); c=ax(s)+np.stack([0*s,.0016*np.sin(s*31),.0010*np.cos(s*27)],-1); vv,ff,_=tube(c,(.0030-.0019*np.linspace(0,1,70))*(1+.22*noise3(c,130,47,2)),12,cap=False); st.add(things.place(vv,at,yaw),ff); e0=ax(np.array(-.05))
    c=bez([e0,e0+[.020,.004,.001],(.134,.012,.030),(.150,.014,.022)],40); vv,ff,_=tube(c,.0026+.0008*noise3(c,120,44)+.0010*np.exp(-((np.linspace(0,1,40)-.40)/.06)**2),14,cap=False); st.add(things.place(vv,at,yaw),ff)
    c=bez([(.150,-.022,.0125),(.151,-.004,.017),(.150,.014,.022),(.149,.030,.026),(.151,.046,.0245)],50); vv,ff,_=tube(c,.0040+.0007*noise3(c,90,45,3),16,cap=False); vv=np.r_[vv,c[:1],c[-1:]]; k=len(vv); j=np.arange(16); ff=np.r_[ff,np.stack([np.full(16,k-2),(j+1)%16,j,j],-1),np.stack([np.full(16,k-1),k-18+j,k-18+(j+1)%16,k-18+(j+1)%16],-1)]; st.add(things.place(vv,at,yaw),ff)
    for x,y,rad in((-.142,-.040,.0084),(.010,-.066,.0074)): T0=len(P); berry(np.array([x,y,rad*.97]),rad,np.array([x+.01,y+.004,rad*1.4]),T0+int(x*100)%7)
    allv=b.verts(); touch=things.place([[.118,-.006,.040]],at,yaw)[0]; G=Gild('grapes',touch,things.reach(allv,touch)*.96,g); m=mats.grape(G); b.make('grapes',m); st.make('grapestem',mats.woody(G,'gstem',(.20,.17,.045),(.40,.36,.13),.6)); return G
def leaf_of_old(at,yaw,g,q):
    """the vine leaf of the first bunch, kept as it is"""
    before=set(bpy.data.objects); G=things.grapes(at,yaw,g,q)
    for o in set(bpy.data.objects)-before:
        if o.name.split('.')[0] in('grapes','grapestem'): bpy.data.objects.remove(o)
def bunch(at,yaw,g,q=1.): leaf_of_old(at,yaw,g,q); return grapes(at,yaw,g,q)
# ------------------------------------------------------------ apple, potato, bowls, doorposts
def apple(at,g,q=1.,tilt=(.24,.10),yaw=.5):
    n,m=int(260*q),int(420*q); pr=bez([(1e-4,.0110),(.005,.0075),(.0120,.0022),(.0195,.0002),(.0290,.0042),(.0364,.0150),(.0394,.0295),(.0384,.0440),(.0330,.0568),(.0245,.0632),(.0165,.0640),(.0095,.0612),(.0045,.0555),(1e-4,.0515)],n); v,f=lathe(pr,m); a=np.arctan2(v[:,1],v[:,0]); h=v[:,2]/.0655; r=np.hypot(v[:,0],v[:,1])/.0385; sg=np.linspace(0,1,n).repeat(m)
    v[:,2]+=.0016*np.cos(a*5+.4)*np.exp(-((h-.03)/.16)**2)*r+.0011*np.cos(a*5+1.2+.3*np.sin(a*2))*np.exp(-((h-1.)/.14)**2)*r; u=v-[0,0,.033]; k=1+.030*noise3(u,16,301)+.014*noise3(u,42,302,2)+.0035*noise3(u,190,303,2); v[:,:2]*=(k*(1+.045*np.cos(a-1.)))[:,None]; v[:,2]*=1+.07*np.cos(a+.8)*r
    for x,y,z,s,d in((-.020,-.030,.030,.0060,.0011),(.026,-.024,.043,.0050,.0008),(.004,-.037,.022,.0036,.0007)): v[:,:2]*=(1-d/.036*np.exp(-((v-[x,y,z])**2).sum(1)/s**2))[:,None]          # small bruises
    M=rot((1,0,0),tilt[0])@rot((0,1,0),tilt[1]); at=np.array([*at[:2],0.]); w=v@rot((0,0,1),yaw).T@M.T; w[:,2]-=w[:,2].min(); w=things.seat(w+at,-.0006); off=w[0]-(v[0]@rot((0,0,1),yaw).T@M.T); G=Gild('apple',at+[-.02,-.02,.055],.095,g)
    n_=mat('apple'); s=n_.sep(n_.attr('loc','Vector')); lat=s[2]; dr=n_.xyz(s[0],s[1],0); L=n_.attr('loc','Vector'); st1=n_.noise(n_.xyz(n_.mul(s[0],15),n_.mul(s[1],15),n_.mul(lat,2.6)),1.,4,.65); st2=n_.noise(n_.xyz(n_.mul(s[0],38),n_.mul(s[1],38),n_.mul(lat,5.5)),1.,3,.7); blush=n_.map(n_.add(n_.add(n_.mul(s[0],-.42),n_.mul(s[1],-.22)),n_.mul(n_.m2('SUBTRACT',n_.noise(L,2.1,3),.5),.9)),-.38,.42)
    red=n_.map(n_.add(n_.add(n_.mul(blush,.95),n_.mul(st1,.75)),n_.mul(st2,.35)),.60,1.30); c=n_.mix(n_.map(n_.noise(L,3.2,3),.35,.65),(.36,.30,.045,1),(.50,.37,.075,1)); c=n_.mix(n_.mul(red,.93),c,(.170,.0085,.012,1)); c=n_.mix(n_.mul(red,n_.map(st2,.44,.74,0,.55)),c,(.095,.008,.009,1)); c=n_.mix(n_.mul(red,n_.map(st1,.34,.47,.38,0)),c,(.33,.10,.030,1))
    P=mats.P(n_); sp=n_.vor(P,330,'F1'); on=n_.map(n_.noise(P,85,2),.45,.58); len_=n_.mul(n_.map(sp,.10,.17,1,0),on); c=n_.mix(n_.mul(len_,.65),c,(.60,.44,.20,1)); rus=n_.map(n_.add(n_.attr('dimple'),n_.mul(n_.m2('SUBTRACT',n_.noise(P,160,5,.7),.5),.75)),.34,.72); c=n_.mix(n_.mul(rus,.85),c,(.27,.16,.055,1)); br=n_.map(n_.noise(n_.vmap(P,(4,1,9)),38,3),.63,.72); c=n_.mix(n_.mul(br,.5),c,(.16,.075,.02,1))
    wax=n_.noise(P,120,5,.65); H=n_.add(n_.add(n_.mul(n_.noise(P,520,3,.5),.00006),n_.mul(rus,n_.mul(n_.noise(P,900,4,.7),.00022))),n_.mul(len_,-.00004)); gild(n_,mats.pbsdf(n_,Base_Color=c,Roughness=n_.add(n_.add(.27,n_.mul(wax,.34)),n_.mul(rus,.32)),Normal=n_.bump(H,1.),Subsurface_Weight=.35,Subsurface_Radius=(.004,.0012,.0005),Subsurface_Scale=1.,Specular_IOR_Level=.45),G,n_.add(H,n_.mul(n_.noise(P,110,3),.0005)),hammer=.45,flat=(.30,.07,.03))
    dim=np.where(sg>.5,1-sst(r,.12,.42),0)*(sg>.72)+np.where(sg<.12,1-sst(r,.10,.38),0); obj('apple',w,f[:,::-1],n_.m,attrs=dict(loc=np.stack([np.cos(a)*np.minimum(r+.25,1),np.sin(a)*np.minimum(r+.25,1),h],-1),dimple=dim))
    c=bez([(0,0,.050),(.0006,.0004,.060),(.0030,.0008,.0705),(.0078,.0,.0790)],40); t,ff,_=tube(c,np.interp(np.linspace(0,1,40),[0,.5,.88,1],[.0012,.0010,.0014,.0019])*(1+.12*noise3(c,400,304)),12,cap=False); t=np.r_[t,c[-1:]]; j=np.arange(12); k=len(t)-1; ff=np.r_[ff,np.stack([np.full(12,k),k-12+j,k-12+(j+1)%12,k-12+(j+1)%12],-1)]; obj('applestem',t@rot((0,0,1),yaw).T@M.T+off,ff,mats.woody(G,'applestalk',(.11,.060,.028),(.25,.155,.07),.75,.2,1.6)); return G
def potato(at,q=1.,yaw=.35):
    n,m=int(420*q),int(640*q); u,f=things.ball(m,n); s=np.sign(u)*np.abs(u)**.92; v=s*[.0580,.0390,.0320]; v*=(1+.075*noise3(u,.9,411)+.028*noise3(u,2.1,412)+.007*noise3(u,6,413,2))[:,None]; v[:,2]+=.004*np.sin(v[:,0]*38+.6); r=np.random.default_rng(5); eye=np.zeros(len(v)); nr=u*[.7,1,1.2]; nr/=np.linalg.norm(nr,axis=1)[:,None]; D=np.zeros(len(v))
    E=np.array([(-.62,-.60,.42),(-.12,-.90,.30),(.42,-.74,.46),(.10,-.42,.88),(-.42,-.20,.86),(.66,-.30,.62),(.86,-.45,-.05),(-.90,-.32,.12),(.30,.45,.82),(-.2,.7,.6),(.05,-.93,-.28),(-.985,.10,.10)]); E/=np.linalg.norm(E,axis=1)[:,None]
    for c in E:                                                                              # eyes: a shallow dish under a curved brow, a tiny bud in it
        t1=np.cross([0,0,1.],c); t1/=np.linalg.norm(t1)+1e-9; t2=np.cross(c,t1); w=r.uniform(.75,1.2)*.085; a,b=(u@t1)/w,(u@t2)/w; fr=(u@c)>.4; b2=b-.42*a*a+.35; dish=np.exp(-(a/1.05)**2-(np.where(b2>0,b2/.20,b2/.75))**2)*fr; brow=np.exp(-(a/1.15)**2-((b2-.42)/.24)**2)*fr; bud=np.exp(-((a*a+(b+.22)**2)/.030))*fr; D+=-.0019*dish+.0007*brow+.0008*bud; eye=np.maximum(eye,dish)
    p=v.copy(); D+=.00020*noise3(p,170,414,3)+.00010*noise3(p,520,415,2); v+=nr*D[:,None]; b0=np.percentile(v[:,2],6); v[:,2]=np.where(v[:,2]<b0,b0+.22*(v[:,2]-b0),v[:,2]); v[:,2]-=v[:,2].min(); w=things.place(v,(*at[:2],0),yaw); w=things.seat(w,-.0016)
    k=mat('potato'); P=k.attr('loc','Vector'); a=k.noise(P,42,5,.62); b=k.noise(P,260,5,.7); c=k.mix(k.map(a,.30,.70),(.190,.105,.052,1),(.325,.200,.100,1)); net=k.vor(k.n('VectorMath',{0:P,1:k.n('VectorMath',{0:k.noise(P,170,3,out=1),1:(.006,.006,.006)},operation='MULTIPLY')},operation='ADD'),150,'DISTANCE_TO_EDGE'); sk=k.mul(k.map(net,.02,.16,1,0),k.map(k.noise(P,55,3),.42,.62)); c=k.mix(k.mul(sk,.45),c,(.44,.30,.165,1)); c=k.mix(k.mul(k.map(b,.55,.75),.45),c,(.23,.135,.065,1))
    ln=k.vor(P,230,'F1'); le=k.mul(k.map(ln,.10,.20,1,0),k.map(k.noise(k.vmap(P,(2,2,2)),90,2),.50,.60)); c=k.mix(k.mul(le,.8),c,(.17,.095,.045,1)); ey=k.attr('eye'); c=k.mix(k.mul(ey,.78),c,(.085,.045,.022,1)); so=k.mul(k.map(k.add(k.noise(k.vmap(P,(7,3,1)),62,6,.72),k.mul(ey,.16)),.49,.62),1.); c=k.mix(k.mul(so,.78),c,(.085,.055,.032,1)); H=k.add(k.add(k.mul(b,.00022),k.mul(sk,.00016)),k.add(k.mul(le,.00012),k.mul(k.mul(so,k.noise(P,700,4,.7)),.00045)))
    k.end(mats.pbsdf(k,Base_Color=c,Roughness=k.add(.52,k.mul(so,.35)),Normal=k.bump(H,1.),Specular_IOR_Level=.30,Subsurface_Weight=.12,Subsurface_Radius=(.003,.0015,.0007),Subsurface_Scale=1.)); obj('potato',w,f,k.m,attrs=dict(loc=p,eye=np.clip(eye,0,1)))
    B=Bag(); uu,ff=things.ball(14,10); a0=np.array(at[:2])
    for i in range(26): e=.0004+.0022*r.power(.35)*r.random(); d=r.normal(0,1,2)*[.040,.022]+[0,-.030]; x=uu*e*[1,r.uniform(.6,1),r.uniform(.4,.8)]*(1+.4*noise3(uu+i,1.5,416))[:,None]; x[:,2]-=x[:,2].min(); B.add(things.seat(x+[*(a0+d),0],-.0001),ff)                                   # a little dry soil fallen off it
    B.make('soil',mats.woody(Gild('none',(0,0,0),1,0),'soilm',(.085,.058,.036),(.17,.118,.072),.95,0))
def claybowl(at,s=1.,seed=3,fill=True,name='clay'):
    v,f=lathe(bez([(.001,0),(.020,.0004),(.028,.003),(.027,.007),(.046,.018),(.061,.036),(.0655,.0485),(.0635,.0505),(.0605,.0480),(.055,.036),(.042,.0215),(.022,.0125),(.001,.0110)],150),300,.012,seed); v=v+np.stack([noise3(v,45,420+seed+i,2) for i in range(3)],1)*.0007; w=things.seat(v*s+[*at[:2],0],-.0006); obj(name,w,f[:,::-1],mats.woody(Gild('bowl',tuple(at),1,0),name+'m',(.27,.135,.070),(.43,.255,.145),.72,0,.45)); z=w[:,2].min()
    if fill:
        r=np.random.default_rng(seed); u,ff=things.ball(26,18); P=[]; B=Bag()
        for i in range(400):
            if len(P)>=34: break
            a=r.uniform(0,6.3); d=.047*np.sqrt(r.random()); x=np.array([d*math.cos(a),d*math.sin(a)]); zz=.0125+1.6*d**1.0*.42+.0062
            for p in P:
                e=np.hypot(*(p[:2]-x)); zz=max(zz,p[2]+math.sqrt(max(.0136**2-e*e,0))*.92 if e<.0136 else 0)
            if zz>.058: continue
            P.append(np.array([*x,zz]))
        for i,p in enumerate(P): R=rot(tuple(r.normal(size=3)),r.uniform(0,6)); B.add((u*[.0064,.0064,.0088]*r.uniform(.85,1.1)*(1+.03*noise3(u+i,1.4,430))[:,None]@R.T+p)*s+[*at[:2],z],ff,gid=r.random())
        n=mat('olive'); g=n.attr('gid'); PP=mats.P(n); c=n.mix(n.map(n.add(g,n.mul(n.noise(PP,130,4),.5)),.45,.95),(.028,.014,.018,1),(.115,.095,.026,1)); n.end(mats.pbsdf(n,Base_Color=c,Roughness=n.add(.20,n.mul(n.noise(PP,300,4),.25)),Normal=n.bump(n.mul(n.noise(PP,420,3),.00012),1.))); B.make('olives',n.m)
def hewn(C,L,w,d,axis,seed,nl=420,nr=160):
    """squared old timber centred at C: adze marks, worn arrises, pegs; carries the wood shader's own coordinates"""
    x=np.linspace(-L/2,L/2,nl)[:,None]; t=np.linspace(0,2*np.pi,nr,endpoint=False)[None]; sq=lambda c: np.sign(c)*np.abs(c)**.24; Y=w/2*sq(np.cos(t))+0*x; Z=d/2*sq(np.sin(t))+0*x; p=np.stack([x+0*t,Y,Z],-1).reshape(-1,3); a=noise3(p*[1,1.3,1.3]+seed,9,501,2); b=noise3(p*[1,.5,.5]+seed*2,20,502,2); k=1-.012*np.abs(a)-.010*sst(b,.15,.6); v=p.copy(); v[:,1:]*=k[:,None]; v[:,1]+=.012*np.sin(p[:,0]*1.6+seed); r=np.random.default_rng(seed); wc=np.c_[p[:,0]+seed*3.1,p[:,1]+r.uniform(-.05,.05),p[:,2]+r.uniform(.10,.16)]; ed=np.minimum(np.abs(np.abs(np.cos(t))-np.abs(np.sin(t))),1); edge=np.broadcast_to(1-sst(ed,.0,.30),(nl,nr)).ravel()
    R=dict(x=np.eye(3),z=np.array([[0,0,1],[1,0,0],[0,1,0.]]))[axis]; v=v@R+np.array(C); return v,gridfaces(nl,nr,wrap=True),dict(wc=wc,edge=edge)
def goldwood(name,G,a,b,**k):
    """the shared old timber with the gold front mixed in; its grain stays as relief in the metal"""
    m=oldwood.oldwood(name,a,b,**k); n=NT.__new__(NT); n.m=m; n.t=m.node_tree; n.out=[x for x in n.t.nodes if x.type=='OUTPUT_MATERIAL'][0]; sh=n.out.inputs[0].links[0].from_socket; bp=[x for x in n.t.nodes if x.type=='BUMP'][0]; h=bp.inputs['Height'].links[0].from_socket; return gild(n,sh,G,n.mul(h,.8),hammer=.40,rough=.02,dirt=n.map(n.noise(mats.P(n),9,5,.7),.50,.72,0,.5),fine=.6,flat=tuple((x+y)/2 for x,y in zip(a,b)))
def door(O,q):
    """two old doorposts and their lintel from inside; the opening is only light"""
    room.build(O); O.setdefault('ev','.0'); O.setdefault('bloom','.6'); hide('bronzeware','stand','lamps','flames','cloth'); reglow('gb',float(O.get('door',9.)),low=(1.,.90,.70)); J('garden_back').visible_shadow=False; J('garden_back').visible_glossy=True; gm=J('garden_back').data.materials[0]; o=obj('outside_ground',np.array([[-3.,6.60,room.FL-.02],[5.,6.60,room.FL-.02],[5.,8.7,room.FL+.0],[-3.,8.7,room.FL+.0]]),np.array([[0,1,2,3]]),gm,smooth=False); o.visible_shadow=False
    G=Gild('door',(.43,6.2,.55),3.1,0.); M=goldwood('doorwood',G,(.25,.150,.082),(.105,.055,.028),grey=.18,dust=.10,grime=.7,vary=.3,tool=1.3,checks=1.2,knots=.8); Y=6.33; H=1.55+.76
    for i,(C,L,w,d,ax) in enumerate((((.305,Y,room.FL+H/2),H,.27,.27,'z'),((1.795,Y,room.FL+H/2),H,.27,.27,'z'),((1.05,Y-.02,1.55+.13),2.35,.31,.27,'x'))): v,f,a=hewn(C,L,w,d,ax,11+i,int(520*q),int(200*q)); obj('post%d'%i,v,f[:,::-1],M,attrs=dict(wc=a['wc'],edge=a['edge'],end=0*a['edge'],rnd=np.full(len(v),(.35,.7,.5)[i],np.float32)))
    st=bpy.data.materials['flag']; b=Bag()
    for i,x in enumerate((.305,1.795)): v,f,_=hewn((x,Y-.02,room.FL+.05),.40,.37,.13,'x',31+i,60,80); b.add(v[:,:],f[:,::-1])
    v,f,_=hewn((1.05,Y+.04,room.FL+.015),1.3,.36,.07,'x',41,120,80); b.add(v,f[:,::-1]); b.make('sills',st)
    B=Bag(); u,f=things.ball(40,24)                                                           # square-headed wooden pegs and round bronze nail heads
    for x in(.305,1.795):
        for z in(-.42,.32,1.02): 
            for dx in(-.055,.055): B.add(u*[.017,.012,.017]*(1+.10*noise3(u+z+dx,1.5,503))[:,None]+[x+dx,Y-.135,z],f)
    n=mat('nails'); p=mats.P(n); gild(n,mats.pbsdf(n,Base_Color=n.mix(n.noise(p,60,5),(.16,.085,.040,1),(.42,.25,.11,1)),Metallic=1.,Roughness=.42),G,0,hammer=.6); B.make('nails',n.m)
    s=dress.sun((-.42,-1.0,-.62),float(O.get('sun',26.)),(1.,.80,.54),1.3); J('door').data.energy=float(O.get('doorlight',95.)); dress.scale_fill(float(O.get('inside',.55)),only=('court1','court2','right')); room.area('postfill',(.4,3.2,1.4),(1.05,6.4,.4),1.6,1.0,float(O.get('postfill',16.)),(1.,.86,.68))
def potatoview(O,q):
    pt=(-.112,-.055); b1=(.060,.035); b2=(-.010,.175); linen(O,[(-.275,.070,.036),(*pt,.040),(*b1,.034),(*b2,.040)]); things.cup((-.262,.070,.0022),.22,0,q); potato(pt,q); claybowl(b1,1.,3,True,'clayA'); claybowl(b2,1.25,8,False,'clayB'); O.setdefault('ev','.10'); dress.sun((3.1,-1.15,-1.35))
def appleview(O,q):
    a=(.098,-.108); linen(O,[(.0,.055,.085),(-.275,.070,.036),(.225,-.045,.055),(.285,.255,.036),(*a,.026)]); things.cup((-.275,.070,.0022),.22,0,q); bread.loaf((.0,.055,.0022),0,0,q); bunch((.262,-.028,.0022),.25,0,q); apple(a,.5,q); O.setdefault('ev','.10'); dress.sun((3.1,-1.15,-1.35))
FEET=[(.0,.055,.085),(-.275,.070,.036),(.225,-.045,.055),(.285,.255,.036),(.114,-.222,.062),(-.13,-.18,.05)]
AT=dict(cup=(-.275,.070,.0022),loaf=(.0,.055,.0022),rose=(-.120,-.205,.0022),reed=(.285,.255,.0022))
def seat(O,q):
    """what the king sees when he sits down: the breakfast, his table's edge, the light of the doorway"""
    ev=O.get('time')=='evening'; linen(O,FEET); things.cup(AT['cup'],.22,0,q); bread.loaf(AT['loaf'],0,0,q); bunch((.235,-.040,.0022),.25,0,q); things.rose(AT['rose'],0,0,q); things.reed(AT['reed'],0,0,q)
    if not ev: reglow('gb',float(O.get('door',9.)),low=(1.,.88,.64)); O.setdefault('ev','.10'); return
    dress.evening(.13); m=[o for o in bpy.data.objects if o.name=='garden_back'][0]; reglow('gb',float(O.get('dusk',.30)),top=(.16,.27,.85),low=(.42,.33,.52),z=(-.7,1.3)); p=float(O.get('lamp',2.3)); dress.lampprop((-.415,-.075,.0),1,1.3,-.5,power=p); dress.lampprop((.445,.125,.0),1,1.3,-2.4,power=p); dress.lampprop((.075,.300,.0),1,1.25,-1.9,power=p*.8); bo=J('bounce').data; bo.energy=float(O.get('bounce2',1.6)); bo.color=(1.,.62,.32); k=float(O.get('hearth',1.)); room.area('hearth',(-.7,-2.1,1.35),(0,.05,.05),2.2,1.1,15.*k,(1.,.60,.30)); room.area('hearth2',(1.9,.9,1.0),(.1,.05,.05),.9,.9,4.*k,(1.,.62,.32)); J('flames').data.materials[0].node_tree.nodes; O.setdefault('ev','.55')
    for i,(x,y,z,e) in enumerate(((-.25,2.7,-.10,9.),(2.0,3.3,-.05,6.))): l=bpy.data.lights.new('roomlamp%d'%i,'POINT'); l.energy=e; l.color=(1.,.52,.20); l.shadow_soft_size=.03; k=bpy.data.objects.new(l.name,l); bpy.context.scene.collection.objects.link(k); k.location=(x,y,z); k.visible_glossy=False
def grapesview(O,q):
    linen(O,FEET); bread.loaf(AT['loaf'],0,0,q); things.reed(AT['reed'],0,0,q); bunch((.262,-.038,.0022),.25,0,q)
