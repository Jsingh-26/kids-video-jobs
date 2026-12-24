"""gordion set. python scene.py OUT.png CAMERA W H SPP [era=1957|ancient patina=0..1 exr=1 dev=CPU|OPTIX seed=1 threads=2 crop=x0,x1,y0,y1 ev=0 raw=1]"""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *; import mats,props; from props import pts
A=sys.argv[1:]; OUT,CAM,W,H,SPP=A[0],A[1],int(A[2]),int(A[3]),int(A[4]); O=dict(a.split('=',1) for a in A[5:]); T0=time.time()
ERA=O.get('era','1957'); OLD=ERA!='ancient'; SEED=int(O.get("seed",1)); reseed(SEED); rng=np.random.default_rng(SEED)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; cy=sc.cycles
THR=int(O.get('threads',2)); 
if THR>0: sc.render.threads_mode='FIXED'; sc.render.threads=THR
ROOMS=('room','plan','lampin','floor','cauldrons'); PAT=float(O.get('patina',({'bowls':.60,'table':.60,'room':.97,'plan':.97,'lampin':.97,'floor':.76,'cauldrons':.85,'weave':.93,'cloth':.93,'leftovers':.85,'brooch':.62,'bag':.60}.get(CAM,.57)) if OLD else .14 if CAM=='cauldrons' else .03)); LAMPS=float(O.get('lamps',0)); C=bpy.context.scene.collection
def kelvin(t): 
    t/=100; r=1 if t<=66 else 1.292936*(t-60)**-.1332; g=.390082*math.log(t)-.631841 if t<=66 else 1.129891*(t-60)**-.0755; b=1 if t>=66 else (0 if t<19 else .543207*math.log(t-10)-1.196254); return tuple(max(0,min(1,x))**2.2 for x in (r,g,b))
def light(kind,loc,to=None,power=100,col=(1,1,1),size=.1,name=None,**k):
    l=bpy.data.lights.new(name or kind,kind); l.energy=power; l.color=col; 
    if kind=='AREA': l.size=size
    elif kind=='SUN': l.angle=size
    else: l.shadow_soft_size=size
    for a,b in k.items(): setattr(l,a,b)
    o=bpy.data.objects.new(l.name,l); C.objects.link(o); o.location=loc
    if to is not None: o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
def camera(loc,to,lens,f=None,focus=None,roll=0,shift=(0,0)):
    c=bpy.data.cameras.new('cam'); c.lens=lens; c.sensor_width=36; c.clip_start=.01; c.clip_end=30000; c.shift_x,c.shift_y=shift; o=bpy.data.objects.new('cam',c); C.objects.link(o); o.location=loc; q=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y'); o.rotation_euler=(q@Euler((0,0,roll)).to_quaternion()).to_euler()
    if f: c.dof.use_dof=True; c.dof.aperture_fstop=f; c.dof.focus_distance=focus or (Vector(to)-Vector(loc)).length; c.dof.aperture_blades=7
    sc.camera=o; return o
def world(col=(0,0,0),s=0.): w=bpy.data.worlds.new('w'); sc.world=w; n=NT(w); n.end(n.n('Background',{'Color':(*col,1),'Strength':s})); return w
def inst(child,P,yaw,scale,normal=None,name='inst'):
    """thousands of copies: one small face per copy"""
    P=np.asarray(P,float); n=len(P); yaw=np.broadcast_to(yaw,(n,)); scale=np.broadcast_to(scale,(n,)); N=np.tile([0,0,1.],(n,1)) if normal is None else np.asarray(normal,float); N=N/np.linalg.norm(N,axis=1)[:,None]; a=np.stack([np.cos(yaw),np.sin(yaw),0*yaw],-1); a-=N*(a*N).sum(1)[:,None]; a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(N,a); s=scale[:,None]/2
    v=np.stack([P-a*s-b*s,P+a*s-b*s,P+a*s+b*s,P-a*s+b*s],1).reshape(-1,3); me=mesh(name,v,np.arange(4*n).reshape(-1,4),smooth=False); o=put(me); o.instance_type='FACES'; o.use_instance_faces_scale=True; o.instance_faces_scale=1; o.show_instancer_for_render=False; ch=put(child) if isinstance(child,bpy.types.Mesh) else child; ch.parent=o; return o
# ============================================================ materials
def setmats():
    M={}
    if OLD:
        M['pine']=mats.wood('pine',(.385,.300,.212),(.172,.112,.070),(.082,.048,.030),film=.42,grey=.6,dust=.50,grime=.9,rough=.72,stain=.6,vary=.42,tool=1.35); M['floor']=mats.wood('floor',(.33,.21,.12),(.17,.09,.045),(.10,.05,.02),film=.5,grey=.6,dust=.85,grime=.9,rough=.8,dustcol=(.235,.182,.126)); M['juniper']=mats.wood('juniper',(.34,.205,.125),(.16,.075,.040),(.10,.045,.02),ringw=.0030,grey=.7,dust=.4,grime=.3,knots=1.3,checks=1.25,rough=.85,tool=.8,vary=.35,bark=1.,film=.45); M['plain']=mats.wood('plain',(.26,.155,.085),(.13,.065,.03),(.08,.035,.015),ringw=.0022,grey=.4,dust=.9 if CAM in ROOMS else .6,grime=.5,knots=.0,checks=.8,rough=.6,tool=.15); M['tray']=mats.wood('walnut',(.15,.085,.045),(.065,.032,.017),(.05,.02,.01),ringw=.0030,dust=.85 if CAM in ROOMS else .35,grime=.7,knots=0,checks=.7,rough=.5,tool=.15)
    else:
        wk=float(O.get('wall',.32 if CAM=='room' else .42 if CAM in('floor','cauldrons','roof') else 1.)); wc=lambda c:tuple(v*wk for v in c); M['pine']=mats.wood('pine',wc((.76,.575,.355)),wc((.56,.345,.165)),wc((.30,.135,.05)),dust=0,grime=.75,rough=.52,stain=.30,checks=.55,vary=.34,knots=.7,tool=1.2); M['floor']=mats.wood('floor',(.62,.37,.20),(.42,.20,.09),(.25,.10,.04),dust=.10,grime=.7,rough=.5,stain=.2,checks=.3); M['juniper']=mats.wood('juniper',(.52,.27,.15),(.30,.12,.06),(.18,.07,.03),ringw=.0026,dust=.1,grime=.3,knots=1.3,checks=.8,rough=.7,tool=.6,vary=.3); M['plain']=mats.wood('plain',(.52,.31,.15),(.32,.16,.065),(.2,.08,.03),ringw=.0022,dust=0,grime=.5,knots=0,checks=.2,rough=.36,tool=.1,gloss=.25); M['tray']=mats.wood('walnut',(.20,.110,.055),(.085,.040,.020),(.05,.02,.01),ringw=.0030,dust=0,grime=.6,knots=0,checks=.2,rough=.33,tool=.1,gloss=.3)
    M['dark']=mats.wood('darkfloor',(.23,.150,.090),(.115,.066,.036),(.07,.035,.018),grey=.5,dust=.52,grime=.9,rough=.75) if OLD else M['floor']; M['bronze']=mats.bronze('bronze',PAT,({'floor':.42,'bowls':.34,'table':.30,'cloth':.62,'weave':.62,'leftovers':.45}.get(CAM,.80 if CAM in ROOMS else .30)) if OLD else 0,dcol=(.27,.215,.150)); M['iron']=mats.iron('iron',.35 if OLD else .0,1. if OLD else 0.); M['dust']=mats.earth('dust',(.20,.150,.100),(.33,.26,.185),1.4); M['clay']=mats.earth('clay',(.30,.13,.065),(.40,.19,.10),6.); M['clay2']=mats.earth('clay2',(.20,.135,.090),(.36,.265,.180),.9); M['stone']=mats.stone('stone',.5)
    img=props.inlayart(); M['inlay']=props.inlaid('inlay',img,.0 if not OLD else float(O.get('aged',.35)),(.10 if CAM=='table' else .45 if CAM in ROOMS else .25) if OLD else .0)
    M['flame']=mats.glow('flame',(1.,.50,.16),90.); n=mat('glass'); M['glass']=n.end(n.n('MixShader',{0:.10,1:n.n('BsdfTransparent',{0:(.95,.93,.88,1)}),2:n.n('BsdfGlossy',{0:(1,1,1,1),'Roughness':.08})})); M['tin']=mats.iron('tin',.2,0.); return M
# ============================================================ the timber room 6.20 x 5.15, walls 3.25
HX,HY,HZ=3.10,2.575,3.25; CH=[.38,.36,.40,.35,.37,.36,.34,.35,.34]
def broken(S,xe,sg,L,y,zc,TH,g,seed,kw,reach=.16,sawn=False):
    """wall timber whose end at xe has been smashed through: a body and long laths torn out at different lengths. sg=+1: the opening lies to the right"""
    q=np.random.default_rng(seed); body=xe-sg*(.0 if sawn else reach*.75); k=dict(kw); k.update(ds=.012); T=timber(L,TH,g,seed=seed,rag=((0,.004) if sawn else (0,.05)) if sg>0 else ((.004,0) if sawn else (.05,0)),**k); addT(S,T,None,(body-sg*L/2,y,zc))
    if sawn: return
    n=9
    for i in range(n):
        for j in range(3):
            h=g/n*q.uniform(.8,1.5); w=TH/3*q.uniform(.7,1.15); l=q.uniform(.12,.20)+reach*q.uniform(.0,1.)**1.5; T=timber(l,w,h,dx=.010,ds=.006,r=.002,wob=.004,rag=(0,l*.16) if sg>0 else (l*.16,0),seed=seed*31+i*3+j,ends=5); T['edge']=T['edge']*.25; R=rotm(q.normal()*.03,q.normal()*.045,q.normal()*.05); addT(S,T,R,(body+sg*(l/2-.07),y+(j-1)*TH/3+q.normal()*.006,zc-g/2+g*(i+.5)/n))
def room(M,opening=True,fine=1.,dust=True,roofgap=False,roof=True):
    S=Soup(); TH=.28; z=0; dx,ds=.05*fine,.03*fine; k=0; wb=.0035 if OLD else .002
    for i,h in enumerate(CH):
        zc=z+h/2; z+=h; g=h-(.003 if not OLD else rng.uniform(.002,.007))
        for w,(ax,L,t,s) in enumerate((('x',2*HX,(0,HY+TH/2),1),('x',2*HX,(0,-HY-TH/2),-1),('y',2*HY,(HX+TH/2,0),1),('y',2*HY,(-HX-TH/2,0),-1))):
            thru=(i+(w>1))%2; L2=L+(2*TH+.16 if thru else -.004); kw=dict(dx=dx,ds=ds,wob=wb,r=.007 if OLD else .004); sd=SEED*1000+i*10+w; j=rng.normal(0,.004 if OLD else .001)
            if opening and w==0 and i in (3,4):                                     # the opening the diggers broke through
                a,b=((.36,1.38),(.46,1.50))[i-3]; broken(S,a,1,a+L2/2,t[1]+j,zc,TH,g,sd,kw,(.20,.13)[i-3]); broken(S,b,-1,L2/2-b,t[1]+j,zc,TH,g,sd+7,kw,.17,sawn=i==4); continue
            T=timber(L2,TH,g,seed=sd,**kw); addT(S,T,AX[ax],(t[0]+(j if w>1 else 0),t[1]+(j if w<2 else 0),zc))
    for i,x in enumerate((-HX+.17,0,HX-.17) if roof else ()):                                      # doubled, stacked cross beams
        for s in (-1,1):
            for lv,(hh,L) in enumerate(((.30,2*HY+.5),(.28,2.9))): T=timber(L,.27,hh-.006,dx=dx,ds=ds,seed=SEED*2000+i*10+s+lv*3,wob=.005,r=.010); addT(S,T,AX['y'],(x+s*.138,0,HZ+.15+lv*.29))
    for s in (-1,1) if roof else ():
        for lv in range(3): T=timber(2*HX-.5,.26,.20,dx=dx,ds=ds,seed=SEED*3700+lv*2+s); addT(S,T,None,(0,s*(HY+.15),HZ+.10+lv*.20))        # plates that carry the eaves
    ev=HZ+.34; rd=HZ+.98; sl=math.atan2(rd-ev,HY); n=7; Ls=math.hypot(rd-ev,HY)
    for s in (-1,1) if roof else ():                                                               # low double-pitched roof
        for j in range(n):
            if roofgap and s>0 and j in (2,3): continue
            u=(j+.5)/n; w=Ls/n; T=timber(2*HX+.5,w-.006,.20,dx=dx,ds=ds,seed=SEED*3000+j*2+s,wob=.004); R=rotm(s*-sl,0,0); addT(S,T,R,(rng.normal(0,.01),s*(HY-u*HY),ev+u*(rd-ev)+.10))
    for s in (-1,1) if roof else ():                                                               # gable infill
        for lv in range(3): T=timber(2*(HY-.75*lv-.35),.26,.29,dx=dx,ds=ds,seed=SEED*3500+lv*2+s); addT(S,T,AX['y'],(s*(HX+.14),0,HZ+.15+lv*.29))
    o=put(S.make('timbers',M['pine'])); bk=mats.simple('backing',(.02,.014,.010),.95)                                     # packed earth behind the joints: no daylight through cracks
    for (x0,y0,x1,y1) in ((-3.6,-2.9,3.6,-2.9),(3.44,-3,3.44,3),(-3.44,3,-3.44,-3),*(() if opening else ((3.6,2.9,-3.6,2.9),))): put(mesh('backing',[[x0,y0,-.3],[x1,y1,-.3],[x1,y1,3.3],[x0,y0,3.3]],np.array([[0,1,2,3]]),mat=bk,smooth=False))
    S=Soup(); E_=HY+.2; y=-E_; k=0
    while y<E_-.02: w=min(rng.uniform(.34,.46),E_-y); w=E_-y if E_-y-w<.2 else w; T=timber(2*HX+.4,w-.006,.20,dx=dx,ds=ds,seed=SEED*4000+k); addT(S,T,None,(0,y+w/2,-.10+rng.normal(0,.002))); y+=w; k+=1
    put(S.make('floor',M['floor']))
    if opening:                                                                    # rough casing, stones and clay glimpsed behind
        S=Soup()
        for i in range(12):
            z=.18+i*.33; r=.165
            if 3<=i<=5: 
                for a,b in ((-3.6,.28+.16*(i==4)),(1.60-.14*(i==4),3.6)): sgn=a<0; T=timber(b-a,2*r,2*r*.98,dx=.04,ds=.02,r=.12,wob=.012,seed=i*7+int(b),pith=(0,0),rag=(0,.09) if sgn else (.09,0),ends=10); addT(S,T,None,((a+b)/2,HY+TH+.32,z))
            else: T=timber(7.2,2*r,2*r*.98,dx=.08,ds=.05,r=.12,wob=.012,seed=i*7,pith=(0,0)); addT(S,T,None,(0,HY+TH+.32,z))
        put(S.make('casing',M['juniper']))
def dustfloor(M,hf=None,heap=(.85,2.35)):
    d=.012; x=np.arange(-HX,HX+d,d); y=np.arange(-HY,HY+d,d); X,Y=np.meshgrid(x,y,indexing='ij'); p=np.stack([X,Y,0*X],-1); e=np.minimum(HX-abs(X),HY-abs(Y)); z=-.0005+.010*fbm(p*1.7,3)+.005*fbm(p*11+5,3)+.022*np.exp(-e/.12)+.0016*perlin(p*60)+.004*np.clip(perlin(p*28+3)-.25,0,1); r=np.hypot((X-heap[0])/1.25,Y-heap[1]); q=np.random.default_rng(5)
    for i in range(26):                                                            # rings and slides left by bowls that moved
        x0,y0=q.uniform(-1.6,2.4),q.uniform(-2.0,1.2); a=q.uniform(0,6.3); l=q.uniform(0,.35)*(i%3==0); u=(X-x0)*np.cos(a)+(Y-y0)*np.sin(a); w=-(X-x0)*np.sin(a)+(Y-y0)*np.cos(a); d_=np.hypot(np.maximum(abs(u)-l,0),w); R_=q.uniform(.05,.12); z-=.011*(1-ss(d_,R_-.018,R_))*(1+.3*perlin(p*20)); z+=.004*np.exp(-((d_-R_-.012)/.012)**2)
    z+=(.20*np.exp(-(r/.40)**2)*(1+.45*fbm(p*7,3))+.035*np.exp(-(r/.95)**2)*(1+.5*fbm(p*5,3)))*(heap[0]<5)
    v=np.stack([X,Y,z],-1).reshape(-1,3); put(mesh('dust',v,grid(len(x),len(y),False,True),mat=M['dust'])); return x,y,z
def rubble(M,hf,c,n,sp,seed=3,kinds=None,smin=.35,smax=1.15):
    g=np.random.default_rng(seed); K=kinds or [props.pebble('peb%d'%i,M['stone'],i) for i in range(6)]; P=[pts(k,500) for k in K]
    for i in range(n):
        k=g.integers(len(K)); s=g.uniform(smin,smax); q=np.linalg.qr(g.normal(size=(3,3)))[0]; q*=np.sign(np.linalg.det(q)); xy=c+g.normal(size=2)*sp; R,t=settle(hf,P[k]*s,xy[0],xy[1],q,24,.4,.04,g); put(K[k],mw=mw(R,t,s))
    return K
def splinters(M,hf,c,n,sp,seed=9):
    g=np.random.default_rng(seed)
    for i in range(n): L=g.uniform(.03,.22); T=timber(L,g.uniform(.006,.03),g.uniform(.004,.014),dx=.012,ds=.006,r=.0015,wob=.003,rag=(L*.12,L*.12),seed=900+i); me=mesh('chip',T['v'],T['q'],dict(wc=T['wc'],edge=T['edge']*.2,end=T['end'],rnd=np.full(len(T['v']),T['rnd'])),mat=M['pine']); R,t=settle(hf,T['v'],*(c+g.normal(size=2)*sp),rotm(g.uniform(-.3,.3),g.uniform(-.2,.2),g.uniform(0,6)),30,.15,.02,g); put(me,mw=mw(R,t))
def motes(n,lo,hi,seed=5,r=.0011):
    g=np.random.default_rng(seed); v,q=ball((0,0,0),1,5,6); m=mats.simple('mote',(.8,.72,.6),.9); P=g.uniform(lo,hi,(n,3)); inst(mesh('mote',v,q,mat=m),P,0,r*np.exp(g.normal(0,.45,n)),name='motes')
def air(dens,lo,hi,an=.45):
    v=np.array([[x,y,z] for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])],float); f=np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]); n=mat('air'); n.end(n.n('VolumeScatter',{'Color':(1,.95,.88,1),'Density':dens,'Anisotropy':an}),'Volume'); put(mesh('air',v,f,mat=n.m,smooth=False)); cy.volume_bounces=0
def furnish(M):
    """vessels and tables standing about; everything is rested on what lies below it"""
    g=np.random.default_rng(SEED+11); hf=HF(-HX,HX,-HY,HY,.01); X,Y,z=dustfloor(M) if OLD else (None,None,None)
    if OLD: xx=np.clip(((np.arange(hf.h.shape[0])*.01)/.012).astype(int),0,len(X)-1); yy=np.clip(((np.arange(hf.h.shape[1])*.01)/.012).astype(int),0,len(Y)-1); hf.h=np.maximum(z[np.ix_(xx,yy)],0.)
    B=[props.bowl('bowl%d'%i,M['bronze'],i,64,192,dent=1.2 if OLD else .4) for i in range(3)]; J=[props.jug(M['bronze'],'jug0',.24),props.jug(M['bronze'],'jug1',.17,1),props.jug(M['bronze'],'jug2',.30,2,True)]; RB=props.bigbowl(M['bronze']); CA=[props.cauldron(M['bronze'],'cauldron%d'%i,b,i) for i,b in enumerate((4,4,2))]; IS=props.ironstand(M['iron']); TB=[props.plaintable(M['plain'],'table%d'%i,i) for i in range(3)]; top,fr=props.pagoda(M['tray'],M['inlay']); SV=props.servingstand(M['inlay'])
    pt={m.name:pts(m,1500) for m in (*B,*J,RB,*CA,IS,*TB,fr,SV)}; dn={m.name:pts(m,60000) for m in (*B,*J,RB,*CA,IS,*TB,fr,SV)}; dn[fr.name]=np.r_[dn[fr.name],pts(top,20000)]
    def rest(m,x,y,yaw=0,tilt=0.,spread=.0,R=None,tries=1): r,t=settle(hf,pt[m.name],x,y,(rotm(0,0,yaw) if R is None else R),tries,tilt,spread,g,dn[m.name]); put(m,mw=mw(r,t)); return r,t
    def loose(m,f,**k):
        for _ in range(12):                                                         # keep off table edges: retry until it lies on the floor
            h0=hf.h.copy(); x,y,R=f(); r,t=settle(hf,pt[m.name],x,y,R,k.get('tries',60),k.get('tilt',.3),k.get('spread',.05),g,dn[m.name])
            if (dn[m.name]@r.T+t)[:,2].min()<.06 and (dn[m.name]@r.T+t)[:,2].max()<.36: put(m,mw=mw(r,t)); return
            hf.h[:]=h0
    for i,(x,y) in enumerate(((2.42,-1.62),(2.46,-.52),(2.40,.62))):
        r,t=rest(IS,x,y,i*1.3); M2=rotm(.0 if not OLD else g.normal()*.05,0 if not OLD else g.normal()*.05,i*.8+.2); hf.stamp(dn[CA[i].name]@M2.T+[x,y,t[2]+.245]); put(CA[i],mw=mw(M2,(x,y,t[2]+.245)))
    r,t=rest(fr,.62,-.42,.42); put(top,mw=mw(r,t))
    for i,(x,y,a) in enumerate(((-.55,1.05,.3),(1.62,1.28,1.2),(-.35,-1.62,-.2),(1.55,-1.75,.5),(-1.9,1.75,.1))): CAM=='floor' and i==2 or rest(TB[i%3],x,y,a)
    for x,y,a in ((-.95,2.33,.05),(2.35,2.28,-.45)): r=rotm(0,0,a)@rotm(.13,0,0)@rotm(0,0,np.pi); hz=hf.drop(pt[SV.name]@r.T+[x,y,0]); put(SV,mw=mw(r,(x,y,hz)))
    if OLD:
        bs=[(.72,-.50,5),(-.50,1.10,4),(1.66,1.25,3),(-.30,-1.60,6),(1.5,-1.75,2)]
        for (x,y,n) in bs:
            for k in range(n): rest(B[k%3],x+g.normal()*.05*(k>1),y+g.normal()*.05*(k>1),g.uniform(0,6),.12,.02,tries=30)
        for k in range(34):
            def f(): x,y=(g.normal(.35,.62),g.normal(-.95,.42)) if k<20 else (g.normal(1.3,.6),g.normal(.35,.5)); return np.clip(x,-1.4,2.8),np.clip(y,-2.3,2.2),rotm(np.pi*(g.random()<(.08 if CAM=='floor' else .3))+g.normal()*.35,g.normal()*.35,g.uniform(0,6))
            loose(B[k%3],f)
        for k,(x,y,j,a) in enumerate(((-.62,1.0,0,0),(1.72,1.2,1,2),(.25,.35,0,1),(1.15,.55,2,-.6),(-.15,-1.05,1,3),(.9,-1.35,0,2.),(-.05,-1.7,1,4),(1.95,.1,1,1),(1.35,-1.65,2,.4),(-.9,.45,1,5))):
            R=rotm(0,0,a) if k in (0,1,3,6,8) else rotm(0,0,a)@rotm(np.pi/2+g.normal()*.1,0,0); rest(J[j],x,y,R=R,tilt=.12 if k not in (0,1,3,6,8) else .01,spread=.03,tries=60)
        for (x,y) in ((-.75,-.35),(1.1,-.95),(.1,1.6)): rest(RB,x,y,g.uniform(0,6),.12,.03,tries=30)
        K=rubble(M,hf,np.array([.88,2.12]),95,(.36,.22),smin=.3,smax=1.3); rubble(M,hf,np.array([.75,1.45]),60,(.75,.5),4,K,smin=.08,smax=.8); rubble(M,hf,np.array([.6,.6]),130,(1.3,1.2),6,K,smin=.04,smax=.16); splinters(M,hf,np.array([.85,1.75]),85,(.55,.42))
        lip=HF(.30,1.52,HY-.02,HY+.75,.01,sum(CH[:3])); lip.h[:4,:]=lip.h[-4:,:]=3.; rubble(M,lip,np.array([.92,HY+.34]),70,(.22,.18),8,K,smin=.25,smax=1.2)                                                    # packing stones caught in the gap
    else:                                                                          # laid for a feast: drink poured, bread, fruit, lamps lit
        n=mat('drink'); n.end(n.pbr((.42,.15,.025),.04,None,Specular_IOR_Level=.6)); a=np.linspace(0,2*np.pi,48,endpoint=False); dk=mesh('drink',np.r_[np.c_[.083*np.cos(a),.083*np.sin(a),a*0],[[0,0,0]]],np.array([[48,i,(i+1)%48] for i in range(48)]),mat=n.m); bm=props.breadmat(); BR=[props.bread(bm,i) for i in range(4)]; OL,OF=props.oillamp(M['clay'],M['flame']); v,q=ball((0,0,0),.0115,10,14); GR=[mesh('grape%d'%i,v*[1,1,1.12],q,mat=mats.simple('grape%d'%i,c,.28,Subsurface_Weight=.3,Subsurface_Radius=(.01,.004,.002))) for i,c in enumerate(((.085,.010,.028),(.20,.24,.05)))]; FG=[mesh('fig',v*[2.1,2.1,2.5]*(1-.25*(v[:,2:]>0.004)),q,mat=mats.simple('fig',(.09,.03,.05),.5))]
        for m in (*BR,OL): pt[m.name]=pts(m,1500); dn[m.name]=pts(m,None)
        def olamp(x,y,yaw,p=16): r,t=rest(OL,x,y,yaw); f=put(OF,mw=mw(r,t)); f.visible_shadow=False; q=r@np.array([.074,0,.062])+t; l=light('POINT',tuple(q),power=p,col=(1.,.62,.32),size=.010,name='flame'); O.get('hot') or soften(l,.09)
        def full(k,x,y): r,t=rest(B[k%3],x,y,g.uniform(0,6)); put(dk,mw=mw(r,t+[0,0,.043]))
        def heap(x,y,ks,n,sc=.07):
            for i in range(n): m=ks[g.integers(len(ks))]; p=pts(m,None); r,t=settle(hf,p,x+g.normal()*sc*.5,y+g.normal()*sc*.5,rotm(*g.uniform(0,6,3)),12,.4,.02,g); put(m,mw=mw(r,t))
        for (x,y,nb,kind) in ((-.55,1.05,3,0),(1.62,1.28,2,1),(-.35,-1.62,3,2),(1.55,-1.75,2,0),(-1.9,1.75,2,1),(.62,-.42,4,3)):
            f=.72 if kind<3 else 1.; olamp(x+.02,y+.03,g.uniform(0,6),6 if kind<3 else 11)
            for k in range(nb): a_=k*2*np.pi/nb+.6+g.normal()*.1; full(k,x+.225*f*math.cos(a_)*1.1,y+.20*f*math.sin(a_))
            if kind==1: [rest(BR[k],x-.10+g.normal()*.01,y+.13+g.normal()*.01,g.uniform(0,6),.05,.005,tries=12) for k in range(3)]
            if kind==2: rest(J[1],x+.02,y+.15,g.uniform(0,6))
        for x,y,w in ((.0,1.75,0),(1.10,.42,1),(-.92,-.42,2)): 
            rest(RB,x,y,g.uniform(0,6))
            if w==2: [rest(BR[k%4],x+g.normal()*.02,y+g.normal()*.02,g.uniform(0,6),.12,.01,tries=30) for k in range(6)]
            else: heap(x,y,GR if w else [GR[0],*FG],90 if w else 60)
        for x,y,j in ((1.9,-1.05,2),(1.72,.10,0),(.95,1.95,0),(-1.30,.62,1),(-.05,-.95,0),(1.25,.75,1)): rest(J[j],x,y,g.uniform(0,6))
        for x,y in ((-1.05,.05),(1.95,1.95),(.9,2.3)): olamp(x,y,g.uniform(0,6),8)
    return hf
def lamp(M,loc,power=16,rot=0):
    b,g,f=props.lantern(M['tin'],M['glass'],M['flame'])
    for m in (b,g,f): o=put(m,loc,(0,0,rot)); o.visible_shadow=m is b
    light('POINT',(loc[0],loc[1],loc[2]+.125),power=power,col=(1.,.55,.25),size=.012,name='lampglow')
# ============================================================ cameras
EV=0.; LOOK='AgX - Medium High Contrast'; FIN={}
def gobo(o,warm=2700,scale=3.2,lo=.12,seed=0.,edge=(.05,1.)):
    """break a lamp's beam up: reflector rings, dirt on the glass, soft shoulder"""
    l=o.data; l.use_nodes=True; t=l.node_tree; t.nodes.clear(); n=NT.__new__(NT); n.t=t; out=t.nodes.new('ShaderNodeOutputLight'); d=n.sep(n.n('TexCoord',out='Normal')); u=n.xyz(n.m2('DIVIDE',d[0],d[2]),n.m2('DIVIDE',d[1],d[2]),seed); a=n.noise(u,scale*2.2,4,.6); f=n.map(a,.30,.66,lo,1.5); R=n.vm('LENGTH',n.xyz(n.sep(u)[0],n.sep(u)[1],0),out='Value'); f=n.mul(f,n.map(R,edge[0]*l.spot_size,edge[1]*math.tan(l.spot_size/2),1,0)); f=n.mul(f,n.add(.85,n.mul(n.m2('SINE',n.mul(R,46.)),.15))); n.t.links.new(n.n('Emission',{'Color':(1,1,1,1),'Strength':f}),out.inputs[0]); return o
def spot(loc,to,power,ang,col=None,size=.05,seed=0.,name='lampbeam',lo=.12): return gobo(light('SPOT',loc,to,power=power,col=col or (1.,.66,.37),size=size,spot_size=ang,spot_blend=1.,name=name),seed=seed,lo=lo)
def dig_lights(M,hf,view):
    """1957: lamps only. One at the broken opening, one stood on the floor; lamps=1 adds more"""
    def stand(x,y,p,rot=0): z=float(hf.h[hf.ij(np.array([[x,y,0.]]))][0])-.004; lamp(M,(x,y,z),p,rot)
    lamp(M,(1.06,HY+.03,sum(CH[:3])+.03),34,.6)                                     # the lantern set down in the opening
    spot((.98,HY+.16,1.80),(.10,-.55,.18),1500,1.25,col=(1.,.70,.42),seed=2.7)                          # the lamp held through it
    spot((.93,HY+.75,1.62),(1.0,HY+.05,1.2),330,1.9,seed=5.,name='breachback')          # a little light on the torn wood from behind
    stand(-.10,.62,20,1.1)
    if LAMPS: k=LAMPS; stand(-1.72,.55,13*k,.3); stand(1.95,-1.02,19*k,2.); stand(.35,-1.75,9*k,4.); light('AREA',(.2,.2,3.0),(.2,.1,0),7*k,kelvin(3300),1.6,'lampbounce')
    world((.45,.62,1.),.022+.012*LAMPS); light('AREA',(-1.9,-1.6,2.55),(1.0,.9,.5),9+4*LAMPS,(.50,.68,1.),2.4,'coolfill')
    if view!='plan': air(float(O.get('air',.025-.008*min(LAMPS,1))),(-3.4,-2.85,-.1),(3.4,2.86,4.4)); motes(5000,(-2.2,-2.2,.1),(2.4,2.6,2.6))
def diggings(M):
    X,Z=np.meshgrid(np.arange(-1.5,3.5,.05),np.arange(-.3,4.,.05),indexing='ij'); put(mesh('tunnel',np.stack([X,4.15+.25*fbm(np.stack([X,0*X,Z],-1)*1.3,3)+.10*fbm(np.stack([X,0*X+4,Z],-1)*5,3),Z],-1).reshape(-1,3),grid(*X.shape),mat=M['clay2']))
def cam_room():
    global EV; mats.LOD=1; M=setmats(); room(M,OLD,roofgap=False); hf=furnish(M)
    if OLD: dig_lights(M,hf,'room'); diggings(M); camera((-2.78,-2.18,1.50),(.95,.34,1.42),20,5.6,3.6,shift=(0,-.035)); FIN.update(wb=(.92,1.,1.20),sat=.94); EV=.72
    else:
        air(.016,(-3.4,-2.85,-.1),(3.4,2.86,5.)); world((.30,.42,.85),.022); light('AREA',(-2.0,-2.3,2.9),(1.4,.3,.6),11.,(.48,.64,1.),2.0,'coolfill'); camera((-2.78,-2.18,1.50),(.95,.34,1.36),22,4.,3.2,shift=(0,-.05)); FIN.update(wb=(.92,1.,1.20),sat=.88); EV=1.2
def cam_plan():
    """the whole 1957 room from straight above, roof lifted off: walls, casing logs, packing stones, everything where it stood"""
    global EV; mats.LOD=1; M=setmats(); room(M,True,roof=False); hf=furnish(M); diggings(M); LAMP=dig_lights(M,hf,'plan'); g=np.random.default_rng(4); S=Soup(); r=.165; ye=HY+.28+.32
    for i in range(4,10):                                                              # the other three sides of the round-log casing
        z=.18+i*.33; T=timber(7.4,2*r,2*r,dx=.05,ds=.03,r=.13,wob=.014,seed=900+i,pith=(0,0),ends=8); addT(S,T,None,(g.normal()*.05,-ye,z))
        for s in (-1,1): T=timber(6.7,2*r,2*r,dx=.05,ds=.03,r=.13,wob=.014,seed=930+i*2+s,pith=(0,0),ends=8); addT(S,T,AX['y'],(s*(HX+.28+.32),g.normal()*.05,z+.16))
    put(S.make('casing2',M['juniper'])); K=[props.pebble('pk%d'%i,M['stone'],60+i,.075,18) for i in range(6)]; n=5200; P=g.uniform((-6.2,-4.2),(6.2,4.4),(n,2)); q=np.maximum(abs(P[:,0])-(HX+.80),abs(P[:,1])-(HY+.80)); P=P[q>-.02]; z=3.08+.10*fbm(np.c_[P*1.1,0*P[:,0]],3)+g.uniform(-.05,.05,len(P)); nr=g.normal(size=(len(P),3))+[0,0,1.2]
    for i in range(6): k=np.arange(len(P))%6==i; inst(K[i],np.c_[P,z][k],g.uniform(0,6.28,k.sum()),np.exp(g.normal(0,.30,k.sum())),nr[k],name='pack%d'%i)
    X,Y=np.meshgrid(np.arange(-6.5,6.5,.05),np.arange(-4.6,4.8,.05),indexing='ij'); m=np.maximum(abs(X)-(HX+.80),abs(Y)-(HY+.80)); Z=3.02+.08*fbm(np.stack([X,Y,0*X],-1),3)-3.*(1-ss(m,-.10,.0)); put(mesh('fill',np.stack([X,Y,Z],-1).reshape(-1,3),grid(*X.shape,False,True),mat=M['clay2']))
    light('AREA',(-1.0,1.6,10.5),(.2,0,0),330,(.66,.80,1.),2.6,'skyglow'); light('AREA',(.2,-.2,7.6),(0,0,0),34,kelvin(3400),.9,'toplamp'); camera((.0,.12,7.15),(0,.1201,0),20); FIN.update(wb=(.94,1.,1.14),sat=.92,vig=.25); EV=.75
def cam_lampin():
    """head and lamp at the broken opening: the first beam into the dark room"""
    global EV; mats.LOD=1; M=setmats(); room(M,True); hf=furnish(M); diggings(M); world((.45,.62,1.),.006); light('AREA',(-2.6,.4,3.0),(.6,-1.4,.3),2.2,(.50,.68,1.),1.6,'coolfill')
    spot((1.23,2.93,1.79),(.35,-.95,.42),1250,.98,seed=float(O.get('gs',4.2)),lo=.10); light('AREA',(.95,3.55,2.0),(.9,2.7,1.4),1.6,(1.,.66,.37),.10,'breachlamp')
    air(float(O.get('air',.040)),(-3.4,-2.85,-.1),(3.4,2.62,4.4)); motes(3500,(-1.6,-2.2,.1),(2.2,1.5,2.2),r=.0008); camera((.93,3.40,1.66),(.46,-1.0,.72),24,4.,3.6); FIN.update(wb=(.92,1.,1.18),sat=.94); EV=.95
def cam_cloth():
    """the folded ochre cloth on a low pine table by the wall. state=a dark, one edge in lantern light; state=b lamp on it, a fold turned back"""
    global EV; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','shared')); import cloth; M=setmats(); g=np.random.default_rng(SEED+3); st=O.get('state','b'); S=Soup(); h=.42; W_,D_=.86,.46
    put(props.lathetable(M['pine'],W_,D_,h,820),(0,0,0),(0,0,.0)); z=h-.02-.38
    for i in range(4): T=timber(3.2,.28,.36-.006,dx=.014 if i in(1,2) else .03,ds=.009 if i in(1,2) else .02,seed=860+i,wob=.004); addT(S,T,None,(.1,D_/2+.10+.14,z+.18)); z+=.36
    put(S.make('wall',M['pine'])); S=Soup()
    for i in range(5): T=timber(3.4,.36,.12,dx=.03,ds=.02,seed=880+i); addT(S,T,None,(0,-1.0+i*.37,-.06))
    put(S.make('floor',M['floor'])); C_=cloth.material(sheen=float(O.get('sheen',1.15))); o=cloth.folded('ochre',.30,.21,C_,layers=6,turn=0. if st=='a' else .42,at=(-.035,-.055,h+.0015),rotz=.20,seed=3)
    me=o.data; v=pts(me,None); zt=v[:,2].max(); k=ss(v[:,2],0.,.010); lay=np.stack([v[:,0]*5,v[:,1]*5,v[:,2]*170],-1)                                  # hands folded this, not a machine: slack, creases, layers out of line
    ed=np.minimum(.15-abs(v[:,0]),.105-abs(v[:,1])); cr=np.stack([v[:,0]*9+v[:,1]*3,v[:,1]*26,v[:,2]*20],-1); sl=k*(.0052*fbm(v*[13,17,30],2)+.0042*np.maximum(perlin(cr),0)**1.2+.0030*np.maximum(perlin(np.stack([v[:,0]*34+v[:,1]*9,v[:,1]*8,v[:,2]*20+4],-1))-.1,0)); v[:,2]+=np.maximum(sl,-.35*v[:,2])+k*.0045*np.exp(-((v[:,1]+.02)/.05)**2)
    v[:,0]+=.0075*perlin(lay)+.0030*perlin(np.stack([v[:,0]*3,v[:,1]*38,v[:,2]*60],-1)); v[:,1]+=.0065*perlin(lay+9.)+.0035*perlin(np.stack([v[:,0]*30,v[:,1]*3,v[:,2]*60+3],-1)); v[:,2]-=.35*np.clip(v[:,2]-.004,0,None)*np.exp(-np.maximum(ed,0)/.018)
    me.vertices.foreach_set('co',v.astype(np.float32).ravel()); me.update()
    if O.get('fuzz','1')=='1': cloth.fuzz(o,14000)
    B=props.bowl('bowl',M['bronze'],1,200,560,dent=1.); hf=HF(-.45,.45,-.25,.25,.004,h); r,t=settle(hf,pts(B,4000),.185,.120,rotm(0,0,.5),20,.02,.002,g); put(B,mw=mw(r,t)); put(props.inbowl(M['dust'],3,.0055),mw=mw(r,t))
    K=[props.pebble('cr%d'%i,M['stone'],70+i,.004,12) for i in range(4)]
    for i in range(46): x,y=g.uniform(-.40,.40),g.uniform(-.22,.21); put(K[i%4],(x,y,h+.0008),g.uniform(0,6,3),g.uniform(.15,.7)) if not(abs(x+.03)<.19 and abs(y+.05)<.15) else None
    cam=(.36,-1.20,h+.50); world((.45,.60,1.),.012 if st=='a' else .020)
    if st=='a': light('SPOT',(-.60,.0,h+.034),(-.17,-.06,h+.022),power=float(O.get('kp',11.)),col=(1.,.66,.37),size=.018,spot_size=.55,spot_blend=1.,name='lanternedge'); light('AREA',(.9,-1.1,1.5),(0,0,h),7.,(.50,.68,1.),.8,'coolfill'); EV=.55
    else: spot((-.50,.27,h+.215),(-.02,-.06,h+.02),float(O.get('kp',46.)),1.25,col=(1.,.74,.47),size=.022,lo=.45); light('AREA',(.9,-1.1,1.4),(0,0,h),4.5,(.52,.70,1.),.8,'coolfill'); light('AREA',(-.9,-.7,1.1),(.1,.1,h),1.0,kelvin(3300),.5,'warmfill'); light('AREA',(-.75,-.05,h+.55),(.25,.33,h+.25),2.4,(1.,.70,.42),.10,'wallglow'); EV=.55
    camera(cam,(.030,.0,h+.045),85*.62 if O.get('wide') else 85,2.8,None); f=Vector(cam)-Vector((-.03,-.13,h+.03)); sc.camera.data.dof.focus_distance=abs(f.dot((Vector(cam)-Vector((.030,.0,h+.045))).normalized())); FIN.update(wb=(.96,1.,1.10),sat=1.)
def cam_leftovers():
    """down into one bronze bowl: the dried crust of the last supper (1957), or lentil stew just served (ancient)"""
    global EV; M=setmats(); g=np.random.default_rng(SEED+5); S=Soup()
    for i in range(3): T=timber(1.1,.26,.05,dx=.008,ds=.005,r=.004,wob=.002,seed=620+i); addT(S,T,None,(.1,-.20+i*.262,-.025))
    put(S.make('board',M['pine'])); B=props.bowl('bowl',M['bronze'],2,240,700,dent=1.); hf=HF(-.3,.3,-.3,.3,.003); r,t=settle(hf,pts(B,4000),0,0,rotm(0,0,.3),10,.01,.001,g); put(B,mw=mw(r,t)); B2=props.bowl('bowl2',M['bronze'],0,160,480,dent=1.); r2,t2=settle(hf,pts(B2,4000),.20,.21,rotm(0,0,2.),10,.02,.002,g); put(B2,mw=mw(r2,t2)); T_=mw(r,t)
    if OLD:
        n=mat('crust'); p=n.n('TexCoord',out='Object'); a=n.noise(p,40,5,.65); b=n.noise(p,230,5,.7); cr=n.n('TexVoronoi',{'Vector':n.vm('ADD',p,n.vm('SCALE',n.noise(p,60,3,out='Color'),Scale=.012)),'Scale':95.},out='Distance',feature='DISTANCE_TO_EDGE'); ck=n.map(cr,.0,.055,1,0); c=n.mix(n.map(a,.35,.65),(.020,.013,.009),(.075,.047,.028)); c=n.mix(n.map(b,.52,.70,0,.8),c,(.16,.105,.062)); c=n.mix(n.mul(ck,.8),c,(.008,.006,.005)); sp=n.map(n.noise(p,95,4,.7),.60,.68); c=n.mix(n.mul(sp,.75),c,(.29,.23,.165)); n.end(n.pbr(c,n.map(a,.3,.7,.42,.85),n.bump(n.add(n.mul(ck,-.0011),n.mul(b,.0011),n.mul(a,.0030)),1.),Specular_IOR_Level=.35))
        put(props.inbowl(n.m,5,.0072,.088,.0022,'crust',120,300,climb=.024),mw=T_); K=[props.pebble('lump%d'%i,n.m,90+i,.0065,20) for i in range(5)]; put(props.inbowl(M['dust'],3,.0055),mw=mw(r2,t2))
        for i in range(34): a_,d=g.uniform(0,6.28),.048*np.sqrt(g.random()); put(K[i%5],Vector(t)+Vector((d*math.cos(a_),d*math.sin(a_),.0085)),g.uniform(0,6,3),g.uniform(.25,1.))
        n=mat('husk'); r_=n.n('ObjectInfo',out='Random'); n.end(n.pbr(n.mix(r_,(.05,.03,.016),(.17,.11,.06)),.75)); v,q=ball((0,0,0),1,10,16); L=mesh('lentil',v*[.0024,.0023,.00085],q,mat=n.m)
        for i in range(150): a_,d=g.uniform(0,6.28),.055*np.sqrt(g.random()); put(L,Vector(t)+Vector((d*math.cos(a_),d*math.sin(a_),.0092+.0012*perlin(np.array([[d*40*math.cos(a_),d*40*math.sin(a_),.5]]))[0])),(g.normal()*.5,g.normal()*.5,g.uniform(0,6)),g.uniform(.7,1.1))
    else:
        lv=.0275; n=mat('broth'); p=n.n('TexCoord',out='Object'); a=n.noise(p,55,5,.6); b=n.noise(p,260,4,.65); c=n.mix(n.map(a,.35,.65),(.115,.048,.014),(.235,.115,.038)); n.end(n.pbr(c,.12,n.bump(n.add(n.mul(a,.0022),n.mul(b,.0007)),1.),Specular_IOR_Level=.5,Subsurface_Weight=.25,Subsurface_Radius=(.006,.0025,.001))); X=.095; put(props.inbowl(n.m,7,lv,X,.0005,'broth',90,260),mw=T_)
        fz=lambda x,y: lv+.0021*fbm(np.array([[x*38,y*38,2.]]),2)[0]; v,q=ball((0,0,0),1,12,18); LM=[]
        for i,(c1,c2) in enumerate((((.21,.105,.035),(.33,.19,.070)),((.13,.075,.028),(.22,.13,.05)))): n=mat('lentil%d'%i); r_=n.n('ObjectInfo',out='Random'); p=n.n('TexCoord',out='Object'); n.end(n.pbr(n.mix(r_,c1,c2),.28,n.bump(n.noise(p,900,3),.0003),Subsurface_Weight=.2,Subsurface_Radius=(.002,.001,.0005),Coat_Weight=.35,Coat_Roughness=.1)); LM.append(mesh('lentil%d'%i,v*[.0031,.0030,.00125],q,mat=n.m))
        N=2300; a_=g.uniform(0,6.28,N); d=.078*np.sqrt(g.random(N)); x,y=d*np.cos(a_),d*np.sin(a_); z=lv+.0021*fbm(np.c_[x*38,y*38,0*x+2.],2)+g.uniform(-.0014,.0016,N)-.0022*ss(d,.070,.078); nr=np.c_[g.normal(0,.55,(N,2)),np.ones(N)]
        for i in range(2): k=g.random(N)<.7 if i==0 else ~k; e=inst(LM[i],np.c_[x,y,z][k],g.uniform(0,6.28,k.sum()),np.exp(g.normal(0,.13,k.sum())),nr[k],name='lentils%d'%i); e.matrix_world=T_
        n=mat('meat'); p=n.n('TexCoord',out='Object'); f=n.noise(n.scl(p,60,340,340),1,4,.6); a=n.noise(p,90,4,.6); c=n.mix(n.map(f,.35,.65),(.17,.085,.045),(.36,.215,.130)); c=n.mix(n.map(a,.50,.70),c,(.085,.036,.017)); n.end(n.pbr(c,n.map(a,.3,.7,.35,.62),n.bump(n.add(n.mul(f,.0022),n.mul(a,.0022)),1.),Coat_Weight=.16,Coat_Roughness=.2,Subsurface_Weight=.12,Subsurface_Radius=(.004,.0015,.001)))
        for i in range(9):
            v,q=ball((0,0,0),1,36,56); u=np.sign(v)*abs(v)**.74; u=u*(1+.38*perlin(v*1.3+i*7)+.16*perlin(v*3.1+i)+.07*perlin(v*[2,11,11]+i))[:,None]*np.array([.0125,.0095,.0085])*g.uniform(.70,1.35,3); a_=i*2.4+g.normal()*.2; d=.060*np.sqrt((i+.6)/9); me=mesh('meat%d'%i,u,q,mat=n.m); put(me,mw=T_@(Matrix.Translation((d*math.cos(a_),d*math.sin(a_),lv-.0006))@Euler((g.normal()*.3,g.normal()*.3,g.uniform(0,6))).to_matrix().to_4x4()))
        n=mat('herb'); r_=n.n('ObjectInfo',out='Random'); n.end(n.n('AddShader',{0:n.pbr(n.mix(r_,(.060,.125,.020),(.17,.25,.055)),.45),1:n.n('BsdfTranslucent',{'Color':(.05,.10,.015,1)})}))
        for i in range(110): L=g.uniform(.0040,.0095); w=L*g.uniform(.22,.42); tt=np.linspace(0,1,8); hw=w*np.sin(np.pi*np.clip(tt,.03,.97))**.8; cz=.0012*np.sin(tt*3+g.uniform(0,3)); vv=np.r_[np.c_[tt*L,hw,cz+.0004],np.c_[tt*L,0*hw,cz],np.c_[tt*L,-hw,cz+.0004]]; me=mesh('herb',vv,np.array([[k*8+j,k*8+j+1,k*8+j+9,k*8+j+8] for k in range(2) for j in range(7)]),mat=n.m); a_=g.uniform(0,6.28); d=.070*np.sqrt(g.random()); xx,yy=d*math.cos(a_),d*math.sin(a_); put(me,mw=T_@Matrix.Translation((xx,yy,fz(xx,yy)+.0031))@Euler((g.normal()*.3,g.normal()*.3,g.uniform(0,6))).to_matrix().to_4x4())
        n=mat('oil'); n.end(n.n('MixShader',{0:.45,1:n.n('BsdfTransparent',{0:(1.,.80,.42,1)}),2:n.pbr((.55,.30,.05),.03,None,Specular_IOR_Level=.8)})); v,q=ball((0,0,0),1,10,28); OI=mesh('oil',v*[1,1,.12],q,mat=n.m)
        for i in range(60): a_=g.uniform(0,6.28); d=.076*np.sqrt(g.random()); xx,yy=d*math.cos(a_),d*math.sin(a_); put(OI,Vector(t)+Vector((xx,yy,fz(xx,yy)+.0013)),(0,0,0),.0008+.0042*g.random()**3)
        n=mat('drinkc'); n.end(n.pbr((.30,.11,.02),.05)); put(props.inbowl(n.m,3,.030,.093,.0001,'drink'),mw=mw(r2,t2))
    light('AREA',(-.42,.34,.40),(0,0,.02),4.2 if OLD else 4.0,kelvin(3600),.12,'lamp'); light('AREA',(.55,-.35,.75),(0,0,0),2.4 if OLD else 2.2,(.62,.78,1.),.5,'coolfill'); light('AREA',(.45,.5,.5),(0,0,0),.6,kelvin(2700),.12,'back'); world((.5,.6,.8),.05)
    camera((.118,-.52,.70),(.008,.013,.018),85,5.,.855); FIN.update(wb=(.96,1.,1.10),sat=1.); EV=.5
def cam_brooch():
    """one arched bronze Phrygian brooch on an old board, two more soft behind"""
    global EV; M=setmats(); g=np.random.default_rng(SEED+3); S=Soup()
    for i in range(3): T=timber(.9,.17,.04,dx=.006,ds=.004,r=.003,wob=.0012,adze=.0008,seed=660+i,ends=6); addT(S,T,None,(.05,-.160+i*.172,-.02))
    put(S.make('board',M['pine'])); hf=HF(-.2,.25,-.2,.3,.0008); bz=mats.bronze('pin',PAT,.16 if OLD else 0,2.4) ; B=[props.brooch(bz,'br%d'%i,1.,studs=(3,5,3)[i],seed=i,fine=1.6 if i==0 else 1.) for i in range(3)]
    for i,(x,y,a) in enumerate(((.0,.0,.18),(.052,.078,2.3),(-.050,.105,-.9))): r,t=settle(hf,pts(B[i],5000),x,y,rotm(0,0,a)@rotm(-np.pi/2+.0,0,0),40,.05,.001,g,pts(B[i],None)); put(B[i],mw=mw(r,t))
    K=[props.pebble('cr%d'%i,M['stone'],70+i,.0016,10) for i in range(4)]
    for i in range(70): put(K[i%4],(g.uniform(-.09,.12),g.uniform(-.06,.2),.0002),g.uniform(0,6,3),g.uniform(.12,.7))
    light('AREA',(-.30,.17,.20),(0,0,.0),1.5,(1.,.74,.47),.055,'lamp'); light('AREA',(.35,-.25,.45),(0,0,0),.9,(.60,.77,1.),.35,'coolfill'); light('AREA',(.25,.4,.25),(0,.03,0),.35,kelvin(2700),.1,'back'); world((.45,.58,.85),.05)
    camera((.05,-.235,.235),(.002,.004,.003),100,5.6,.335); FIN.update(wb=(.96,1.,1.10)); EV=.75
def cam_bag():
    """a cloth bag tipped over, dozens of bronze brooches spilling out"""
    global EV; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','shared')); import cloth; M=setmats(); g=np.random.default_rng(SEED+3); S=Soup()
    for i in range(5): T=timber(1.4,.20,.04,dx=.010,ds=.006,r=.003,wob=.0015,seed=680+i,ends=6); addT(S,T,None,(.05,-.30+i*.203,-.02))
    put(S.make('board',M['pine'])); n,m=150,320; u=np.linspace(0,1,n)[:,None]; a=np.linspace(0,2*np.pi,m,endpoint=False)[None]; X=-.30+.27*u; R=.080*np.sqrt(np.clip(1-((.42-np.minimum(u,.42))/.42)**2.4,0,1))*(1-.34*ss(u,.45,.78)+.34*ss(u,.82,1.)); f=.0055*ss(u,.35,.8)+.0015; q=np.stack([np.cos(a)*2.+0*u,np.sin(a)*2.+0*u,u*2.2+0*a],-1); R=R*(1+.16*perlin(q)+.05*perlin(q*3))+f*np.sin(a*11+3*perlin(q*1.3)+u*1.5)*.8+.002*perlin(q*7); Y=R*np.cos(a)*1.15; Z=R*np.sin(a)*(.78-.25*ss(u,.6,1.))+.052*(1-.35*ss(u,.6,1.)); Z=np.where(Z<.004,.004+.12*(Z-.004)*0+.0008*np.sin(a*30),Z); X=X+.012*np.sin(a*2+1)*ss(u,.8,1.)+0*a
    P=np.stack([X,Y,Z],-1); uv=np.stack([(a/(2*np.pi)*.5+0*u),(u*.27+0*a)],-1); me=mesh('bag',P.reshape(-1,3),grid(n,m,True),uv=uv.reshape(-1,2),mat=cloth.material('sack',sheen=.15,colour=(.21,.150,.095))); b=put(me,(0,.03,0),(0,0,-.35)); so=b.modifiers.new('t','SOLIDIFY'); so.thickness=.0011; so.offset=0
    hf=HF(-.35,.40,-.30,.45,.0015); bz=mats.bronze('pin',PAT,.16 if OLD else 0,2.4); B=[props.brooch(bz,'br%d'%i,k,studs=(3,5)[i%2],seed=i,fine=.75) for i,k in enumerate((1.,.82,1.15,.66,.95))]; Q=[pts(x,700) for x in B]; D=[pts(x,None) for x in B]
    for i in range(int(O.get('n',118))):
        w=g.random()**1.3; x=-.075+.24*w+g.normal()*.012; y=.055-.30*(x+.05)*.36+g.normal()*(.016+.070*w); R,t=settle(hf,Q[i%5],x,y,rotm(0,0,g.uniform(0,6.28))@rotm(-np.pi/2*g.choice([-1,1])+g.normal()*.35,g.normal()*.3,0),26,.35,.010,g,D[i%5]); put(B[i%5],mw=mw(R,t))
    light('AREA',(-.35,.55,.50),(.02,.02,.0),6.5,(1.,.74,.47),.10,'lamp'); light('AREA',(.6,-.5,.8),(0,0,0),3.,(.60,.77,1.),.6,'coolfill'); light('AREA',(.6,.5,.4),(0,.03,0),.9,kelvin(2700),.15,'back'); world((.45,.58,.85),.05)
    camera((.20,-.58,.42),(-.018,.018,.022),60,4.5,.69); FIN.update(wb=(.96,1.,1.10)); EV=.9
def cam_bowls():
    """a stack and a scatter of petalled bowls"""
    global EV; M=setmats(); g=np.random.default_rng(SEED+3); BW=O.get('bw','')
    S=Soup(); y=-1.2                                                                # old floor timbers under them
    for i in range(6): w=g.uniform(.34,.44); T=timber(4.2,w-.006,.12,dx=.012 if i in(2,3) else .03,ds=.008 if i in (2,3) else .02,r=.006,wob=.002,seed=60+i); addT(S,T,None,(.2,y+w/2,-.06)); y+=w
    put(S.make('floor',M['pine'])); hf=HF(-.7,.9,-.6,1.1,.0025)
    if OLD:                                                                        # a thin drift of fine dust, thicker in the joints
        d=.004; X,Y=np.meshgrid(np.arange(-.7,.9,d),np.arange(-.6,1.1,d),indexing='ij'); p=np.stack([X,Y,X*0],-1); z=-.0066+.0042*fbm(p*4,3)+.0022*fbm(p*22+4,3)+.0006*fbm(p*90,2); put(mesh('dust',np.stack([X,Y,z],-1).reshape(-1,3),grid(*X.shape,False,True),mat=M['dust'])); hf.h[:]=np.maximum(0,np.repeat(np.repeat(z,2,0),2,1)[:hf.h.shape[0],:hf.h.shape[1]] if False else 0)
    B=[props.bowl('bowl%d'%i,M['bronze'],i,230,704,dent=1.) for i in range(4)]; P=[pts(b,5000,i) for i,b in enumerate(B)]; D=[pts(b,None) for b in B]
    SD=[props.inbowl(M['dust'],i,.0062+.0012*i,.060,.0026,'silt%d'%i) for i in range(3)] if OLD and PAT>.3 else []
    def rest(k,x,y,R,tilt=.02,spread=.002,tries=40):
        r,t=settle(hf,P[k],x,y,R,tries,tilt,spread,g,D[k]); put(B[k],mw=mw(r,t))
        if SD and r[2,2]>.85: put(SD[len(C.objects)%3],mw=mw(r,t))
        return t
    for k in range(7): rest(k%4,-.13+g.normal()*.006,.10+g.normal()*.006,rotm(0,0,g.uniform(0,6)),.05,.004)
    rest(1,.105,-.045,rotm(0,0,.4),.03,.002); rest(2,.315,.205,rotm(.0,.0,1.),.05,.004); rest(3,.262,.165,rotm(.42,-.30,2.),.10,.006,120); rest(0,-.02,.34,rotm(np.pi,0,.7),.06,.01,60); rest(1,.42,-.02,rotm(np.pi-.1,.1,0),.1,.01,60); rest(2,.52,.36,rotm(.2,0,0),.2,.01); rest(3,-.40,.26,rotm(0,.0,0),.1,.01); rest(0,.24,.47,rotm(-.9,.2,1),.2,.01,120); rest(1,-.28,.52,rotm(.1,.1,0),.1,.01)
    J=props.jug(M['bronze'],'jug',.24); a=pts(J,6000); r,t=settle(hf,a,.02,.72,rotm(0,0,2.4),1,0,0,g); put(J,mw=mw(r,t)); a=pts(J,6000); r,t=settle(hf,a,.55,.75,rotm(0,0,1.)@rotm(np.pi/2,0,0),60,.1,.01,g); put(J,mw=mw(r,t))
    CAU=props.cauldron(M['bronze']); IS=props.ironstand(M['iron']); put(IS,(-.55,1.35,0)); put(CAU,(-.55,1.35,.245),(0,0,.4)); put(IS,(.75,1.6,0)); put(CAU,(.75,1.6,.245),(0,0,1.1))
    S=Soup(); z=0
    for i,h in enumerate(CH[:6]): z+=h; T=timber(5.5,.28,h-.005,seed=300+i,wob=.004); addT(S,T,None,(.2,2.35,z-h/2))
    put(S.make('wall',M['pine'])); 
    if OLD: rubble(M,hf,np.array([.30,-.17]),22,(.25,.03),smin=.04,smax=.13)
    light('AREA',(-1.15,.55,.95),(.02,.1,.03),27,kelvin(3900),.34,'key'); light('AREA',(1.3,1.2,.75),(.1,.1,.05),7,kelvin(2700),.35,'lampside'); light('AREA',(.9,-1.3,1.3),(.1,.2,0),7,(.62,.78,1.),1.1,'coolfill'); light('AREA',(-1.7,1.7,1.2),(.2,2.3,.5),16,kelvin(2700),.5,'back'); world((.42,.50,.66),.09)
    for i in range(4): put(mesh('card',np.array([[-.55+i*.42,-.9,1.35],[-.22+i*.42,-.9,1.35],[-.22+i*.42,-.1,1.62],[-.55+i*.42,-.1,1.62]]),np.array([[0,1,2,3]]),mat=mats.simple('roofbeam',(.16,.10,.06),.8),smooth=False)).visible_shadow=False      # roof timbers, seen only as reflections
    camera((.10,-.80,.50),(.075,.09,.030),62,4.5,.905); FIN.update(wb=(.95,1.,1.12),sat=.98); EV=.85
def cam_table():
    """the inlaid three-legged table"""
    global EV; M=setmats(); g=np.random.default_rng(SEED+3); S=Soup(); y=-1.7
    for i in range(11): w=g.uniform(.34,.44); T=timber(6,w-.006,.12,dx=.03,ds=.02,r=.006,wob=.002,seed=80+i); addT(S,T,None,(0,y+w/2,-.06)); y+=w
    put(S.make('floor',M['dark'])); S=Soup(); z=0
    for i,h in enumerate(CH): z+=h; T=timber(6.8,.28,h-.005,seed=320+i,wob=.004); addT(S,T,None,(0,1.95,z-h/2)); T=timber(5.,.28,h-.005,seed=340+i,wob=.004); addT(S,T,AX['y'],(-2.3,-.4,z-h/2))
    put(S.make('wall',M['pine'])); hf=HF(-2,2.6,-1.4,1.8,.004); top,fr=props.pagoda(M['tray'],M['inlay']); R=rotm(0,0,O.get('yaw') and float(O['yaw']) or .50); hf.stamp(np.r_[pts(fr,200000),pts(top,100000)]@R.T); put(top,mw=mw(R,(0,0,0))); put(fr,mw=mw(R,(0,0,0)))
    B=[props.bowl('bowl%d'%i,M['bronze'],i,120,320,dent=.8) for i in range(3)]; P=[pts(b,4000,i) for i,b in enumerate(B)]; D=[pts(b,None) for b in B]
    def rest(k,x,y,R,tilt=.02,spread=.002,tries=30): r,t=settle(hf,P[k],x,y,R,tries,tilt,spread,g,D[k]); put(B[k],mw=mw(r,t))
    for k in range(3): rest(k,-.13,.14,rotm(0,0,k*2.),.03)
    rest(1,.15,.10,rotm(0,0,1.)); rest(2,-.02,-.16,rotm(0,0,2.)); J=props.jug(M['bronze'],'jug',.24); JL=props.jug(M['bronze'],'jugl',.30,2,True); CA=props.cauldron(M['bronze']); IS=props.ironstand(M['iron']); T2=props.plaintable(M['plain'],'t2',3); SV=props.servingstand(M['inlay'])
    put(IS,(1.35,1.15,0)); put(CA,(1.35,1.15,.245),(0,0,.4)); put(SV,(-1.05,1.60,.0),(.13,0,np.pi)); put(T2,(-1.75,.75,0),(0,0,.4)); put(J,(-1.72,.72,.47),(0,0,2.)); put(IS,(2.35,1.0,0)); put(CA,(2.35,1.0,.245),(0,0,1.4)); r,t=settle(hf,pts(JL,3000),.62,.75,rotm(0,0,.3),1); put(JL,mw=mw(r,t)); put(J,(.35,1.45,0),(0,0,1.))
    if OLD: x,y,z=dustfloor(M,heap=(9,9)); C.objects['dust'].location.z=.001; C.objects['dust'].scale=(.98,.73,.6)
    rest(0,-.62,-.28,rotm(0,0,0),.1); rest(1,.70,-.05,rotm(np.pi-.2,.1,0),.1,.02,60)
    light('SPOT',(-2.0,-1.5,2.2),(.0,-.05,.38),power=620,col=kelvin(4700),size=.12,spot_size=.50,spot_blend=.8,name='key'); light('AREA',(1.6,1.0,1.25),(0,0,.5),30,kelvin(2800),.25,'rim'); light('AREA',(.9,-2.7,.9),(0,0,.35),13,kelvin(5000),1.2,'fill'); light('POINT',(.55,1.45,.55),power=2.6,col=kelvin(2900),size=.1,name='wallglow'); world((.35,.30,.26),.06)
    camera((.33,-2.66,1.10),(.02,0,.355),50,2.8,2.56); FIN.update(wb=(.92,1.,1.18)); EV=.45
def cam_beams():
    """along the log-and-beam wall into the roof corner"""
    global EV; mats.LOD=int(O.get("lod",0)); M=setmats(); room(M,False,float(O.get('fine',.6))); rng2=np.random.default_rng(4)
    world((.12,.13,.16),.05); light('SPOT',(.10,2.22,1.45),(2.2,2.52,2.95),power=520,col=kelvin(4300),size=.035,spot_size=1.15,spot_blend=.9,name='key'); light('AREA',(2.4,-1.2,1.0),(2.9,1.9,3.0),13,kelvin(2700),.25,'lampside'); light('AREA',(-1.5,-.5,2.6),(3.,2.,3.),7,kelvin(6000),1.,'fill'); motes(420,(1.2,1.0,2.2),(2.8,2.5,3.6),r=.00042)
    if OLD and not O.get('noair'): air(.02,(-3.4,-2.85,-.1),(3.4,2.9,4.4))
    for i,(x,z,m) in enumerate(((1.62,2.86,props.bigbowl(M['bronze'],hang=True)),(2.30,2.84,props.jug(M['bronze'],'jug',.19,1)))):          # vessels still hanging from iron nails
        S=Soup(); P=spline([(x,HY+.05,z-.004),(x,HY-.04,z),(x,HY-.100,z+.006)],14); S.add(*tube(P,np.linspace(.0050,.0040,14),10)[:3]); v,q=ball((0,0,0),1,10,14); S.add(v*[.0105,.004,.0105]+[x,HY-.102,z+.006],q); put(S.make('nail',M['iron'])); N=np.array([x,HY-.080,z+.0045])
        if i==0: R=rotm(np.pi/2,0,0)@rotm(0,0,np.pi/2); L=np.array([.200+.0318,0,.078])
        else: R=rotm(0,.456,0); L=np.array([-.075,0,.2375])*.19/.24
        put(m,mw=mw(R,N-R@L))
    camera((.62,1.30,2.30),(2.80,2.40,3.16),27,5.6,2.0); FIN.update(wb=(.93,1.,1.17)); EV=.3
def cam_logs():
    """outside of the casing: rough juniper logs, orange-sized rounded stones heaped against them"""
    global EV; M=setmats(); S=Soup(); g=np.random.default_rng(SEED+8); z=0
    for i in range(9):
        r=g.uniform(.135,.185); L=3.4+g.normal()*.05; T=timber(L,2*r,2*r*.97,dx=.016,ds=.013,r=r*.80,wob=.018,adze=.006,seed=500+i,pith=(g.normal()*.02,g.normal()*.02),rag=(0,.012),ends=14); addT(S,T,None,(-L/2+.62+g.normal()*.06,g.normal()*.015,z+r)); 
        r2=g.uniform(.13,.17); T=timber(2.6,2*r2,2*r2*.97,dx=.016,ds=.013,r=r2*.80,wob=.014,adze=.006,seed=540+i,pith=(g.normal()*.02,g.normal()*.02),rag=(.012,.012),ends=14); addT(S,T,AX['y'],(.28+g.normal()*.02,1.3-.36+g.normal()*.05,z+2*r+.0)); z+=2*r*.985
    put(S.make('logs',M['juniper'])); hf=HF(-3.2,2.6,-2.4,.6,.008); xs=np.arange(-3.2,2.61,.008); ys=np.arange(-2.4,.61,.008)
    X,Y=np.meshgrid(np.arange(-3.6,3.2,.03),np.arange(-3.,1.2,.03),indexing='ij'); f=lambda X,Y: .04*fbm(np.stack([X*1.2,Y*1.2,0*X],-1),4)-.02+np.clip(.80+.30*Y*1.45,0,.7)*1.0*ss(X,1.7,-.4)*(.92+.2*perlin(np.stack([X*.8,0*X,0*X],-1)))
    put(mesh('ground',np.stack([X,Y,f(X,Y)],-1).reshape(-1,3),grid(*X.shape,False,True),mat=M['dust'])); XX,YY=np.meshgrid(xs,ys,indexing='ij'); hf.h[:]=f(XX,YY)[:hf.h.shape[0],:hf.h.shape[1]]; 
    lg=(YY>-.16)&(XX<.75); lg|=(YY>-.40)&(XX>.12)&(XX<.45); hf.h[lg[:hf.h.shape[0],:hf.h.shape[1]]]=9.; put(mesh('backing',[[-3.6,.22,-.2],[.2,.22,-.2],[.2,.22,3.2],[-3.6,.22,3.2]],np.array([[0,1,2,3]]),mat=mats.simple('backing',(.03,.02,.014),.95),smooth=False))
    K=[props.pebble('stone%d'%i,M['stone'],i+20,.044,22) for i in range(10)]; P=[pts(k,350) for k in K]; D=[pts(k,None) for k in K]; n=int(O.get('stones',1500))
    for i in range(n):
        k=i%10; s=float(np.clip(np.exp(g.normal(-.02,.24)),.55,1.6)); q=np.linalg.qr(g.normal(size=(3,3)))[0]; q*=np.sign(np.linalg.det(q)); x=g.uniform(-2.2,1.7); y=-abs(g.normal(0,.55))-.20 if i<n*.93 else g.uniform(-2.2,-.6); 
        if y<-2.2: continue
        R,t=settle(hf,P[k]*s,x,y,q,14,.4,.07,g,D[k]*s); 
        if t[2]<6: put(K[k],mw=mw(R,t,s))
    light('AREA',(-2.6,-2.3,2.1),(-.2,-.1,.8),190,kelvin(3600),.22,'key'); light('AREA',(2.4,-1.5,1.5),(.3,.2,.8),36,kelvin(2500),.4,'lamp'); light('AREA',(0,-3.4,2.6),(0,0,.8),28,kelvin(5600),1.6,'fill'); world((.3,.3,.34),.06)
    camera((.95,-2.25,1.08),(-.22,.0,.80),32,5.6,2.2); FIN.update(wb=(.88,1.,1.28)); EV=.35
    X,Z=np.meshgrid(np.arange(-3.6,4.2,.03),np.arange(-.3,3.8,.03),indexing='ij'); q=np.stack([X,0*X,Z],-1); Y=1.9+.35*fbm(q*.8,3)+.10*fbm(q*3.1,3)-.05*np.abs(perlin(q*[2.2,1,7])); put(mesh('cut',np.stack([X,Y-.0*X,Z],-1).reshape(-1,3),grid(*X.shape),mat=M['clay2'])); light('AREA',(2.2,.2,2.2),(1.6,1.9,1.),40,kelvin(2700),.3,'back')
# ============================================================ the great mound at dawn
SUNDIR=None
def hazemix(n,sh,cam,beta=.00036,H=5.0,low=2.4):
    """analytic ground mist and far haze: no volume, no noise"""
    beta=beta*HZK
    P=pos(n); D=n.n('CameraData',out='View Distance'); z=n.mx(n.sep(P)[2],-2.); zc=max(cam[2],.5); dz=n.sub(z,zc); dz=n.fmix(n.m2('LESS_THAN',n.m2('ABSOLUTE',dz),.05),dz,.05); e1=math.exp(-zc/H); ez=n.m2('EXPONENT',n.mul(z,-1/H)); mean=n.m2('ABSOLUTE',n.mul(n.m2('DIVIDE',n.sub(e1,ez),dz),H)); pat=n.map(n.noise(n.scl(P,.0016,.0042,.02),1,3,.5),.32,.68,.35,1.9); far=n.map(D,110,430,0,1); tau=n.add(n.mul(n.m2('MINIMUM',D,650.),beta*2.6*low,mean,pat,far),n.mul(D,beta*.30)); f=n.inv(n.m2('EXPONENT',n.mul(tau,-1.)))
    v=n.vm('NORMALIZE',n.vm('SUBTRACT',P,cam)); c=n.map(n.vm('DOT_PRODUCT',v,SUNDIR,out='Value'),-.35,.95); col=n.mix(c,HAZE[0],HAZE[1]); return n.n('MixShader',{0:f,1:sh,2:n.n('Emission',{'Color':col,'Strength':1.})})
HZK=1.
HAZE=((.42,.44,.50),(1.25,.80,.46))
def cam_mound():
    global EV,SUNDIR,HAZE,HZK; ST=O.get('state','dawn'); DUSK,AFT=ST=='dusk',ST=='afternoon'; az=math.radians(float(O.get('az',9 if DUSK else -74 if AFT else 68))); el=math.radians(float(O.get('el',2.2 if DUSK else 14. if AFT else 8.5)));
    if DUSK: HAZE=((.17,.15,.23),(1.7,.58,.17)); HZK=.22
    if AFT: HAZE=((.50,.60,.74),(.72,.74,.76))
    SUNDIR=(math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)); g=np.random.default_rng(SEED); R0,H0=150.,53.; cy0=-338.; cx=-30.
    AT={}
    def track(y): return 9*np.sin(y*.012+1.)+4*np.sin(y*.031)+(-30-0)*np.clip(-y/338,0,1.2)**1.0+6
    small=[(cx+math.tan(math.radians(t))*(y+338),y,h,r) for t,y,h,r in ((-25.2,620,11,62),(-30.8,1300,17,96),(24.4,1150,16,88),(28.9,480,8,46),(-22.1,2300,20,150))]
    def ground(X,Y,fine=True):
        p=np.stack([X,Y,0*X],-1); z=1.6*fbm(p*.0021,3)+.5*fbm(p*.011+7,3); D=np.hypot(X,Y); ta=np.degrees(np.arctan2(X-cx,Y-cy0)); rl=lambda s,k: fbm(np.stack([ta*k,0*ta+s,D*.00012],-1),5,.52); z+=ss(D,2600,4300)*1.25*np.clip(26+30*rl(1.,.075)+2.5*rl(4.,.4),0,None)+ss(D,5200,7600)*2.0*np.clip(62+58*rl(9.,.055)+4*rl(13.,.35),0,None)                       # far hills
        def cone(X,Y,h,r,sd):
            d=np.hypot(X,Y); th=np.arctan2(Y,X); u=d/r; q=np.stack([np.cos(th)*2.3+sd,np.sin(th)*2.3,u*.8],-1); u=u*(1+.040*perlin(q)+.022*perlin(q*3.1+5)*ss(u,.4,1.)+.012*perlin(q*7)*ss(u,.6,1.)); k=.11; s=np.sqrt(np.clip(u,0,None)**2+k*k)-k*.55; c=1-s; k2=19.; f=np.log1p(np.exp(np.clip(c*k2,-30,30)))/k2; f=np.where(c<0,f*ss(u,1.75,1.15),f); f=.86*f+.14*f**2; w2=th+.10*perlin(q*[1.5,1.5,5]); q2=np.stack([np.cos(w2)*15+sd,np.sin(w2)*15,u*5],-1)
            if h<40: return h*f*1.08+h*.0065*fbm(q2,3)*ss(1.05-u,0,.3)*ss(u,.03,.3)
            wa=th+.055*perlin(np.stack([np.cos(th)*7,np.sin(th)*7,u*4.],-1))+.02*perlin(np.stack([np.cos(th)*20,np.sin(th)*20,u*11.],-1)); G=lambda n_,s_: np.stack([np.cos(wa)*n_+s_,np.sin(wa)*n_,0*u],-1)
            g1=np.clip(1-np.abs(perlin(G(6.5,3.)))/.16,0,1)**1.5*ss(u,.16,.45)*(.55+.45*perlin(G(9.,8.))); g2=np.clip(1-np.abs(perlin(G(17.,1.)))/.22,0,1)**1.3*ss(u,.34,.62); gd=ss(1.13-u,0,.22); g1=np.clip(g1,0,1)
            fan=np.exp(-((u-1.10)/.10)**2)*(np.clip(perlin(G(6.5,3.))*-3.+.55,0,1)); zz=h*f*1.08; pa=0*u
            for s_,sp in ((1.,4.6),(7.,7.3)): w_=(zz+1.6*perlin(np.stack([np.cos(th)*3.+s_,np.sin(th)*3.,u],-1))+.5*perlin(np.stack([np.cos(th)*14.+s_,np.sin(th)*14.,u],-1)))/sp+s_*.37; d_=np.abs((w_%1)-.5)*sp; pa=np.maximum(pa,np.clip(1-d_/.34,0,1)*ss(perlin(np.stack([np.cos(th)*5.+s_*3,np.sin(th)*5.,np.floor(w_)*1.7],-1)),-.12,.12))
            pa=pa*ss(u,.12,.25)*ss(1.02-u,0,.12); AT['gul'][k_]=np.clip(g1*.9+g2*.55,0,1)*gd; AT['path'][k_]=pa; AT['fan'][k_]=np.exp(-((u-1.06)/.13)**2)*(.35+.65*np.clip(perlin(G(6.5,3.))*-2.+.4+.8*g1,0,1)); AT['u'][k_]=u
            return zz+h*.0065*fbm(q2,3)*ss(1.05-u,0,.3)*ss(u,.03,.3)-((1.3 if AFT else 2.1)*g1+(.35 if AFT else .60)*g2)*gd+.7*fan-.16*pa
        for k in ('gul','path','fan','u'): AT[k]=np.zeros_like(z)+(9. if k=='u' else 0.)
        for i,(x,y,h,r) in enumerate([(0,0,H0,R0),*small]):
            k_=np.hypot(X-x,Y-y)<r*1.75
            if k_.any(): z[k_]+=cone(X[k_]-x,Y[k_]-y,h,r,1.+i*3.)
        tx=track(Y); a=abs(X-tx); sh_=ss(-Y,150,176); rut=np.maximum(np.exp(-((X-tx+.74+.05*perlin(p*[.3,.3,1]))/.17)**4),np.exp(-((X-tx-.74+.05*perlin(p*[.3,.3,1]+7))/.17)**4))*sh_; side=np.exp(-((a-.74)/.42)**2)*sh_*(.55+.6*perlin(p*[.5,.35,1]+3)); on=np.clip(np.maximum(rut,side*1.0+(.18+.5*(perlin(p*.9)>.0))*np.exp(-(a/1.0)**4)*sh_),0,1); z+=-.13*rut+.035*np.exp(-((a-1.08)/.13)**2)*sh_-.03*np.exp(-(a/1.5)**4)*sh_-.03*sh_*np.exp(-(a/1.3)**4)*np.clip(perlin(p*4.2)-.12,0,1)*2; 
        if fine: z+=.05*fbm(p*.35,3)+.018*fbm(p*2.1,2)*(1+on)
        return z,on
    zc=float(ground(np.array([cx]),np.array([cy0]))[0][0])+3.4; cam=(cx,cy0,zc)
    if AFT: zc=zc-3.4+.62; cam=(cx+3.5,cy0,float(ground(np.array([cx+3.5]),np.array([cy0]))[0][0])+.62)
    na,nr=1000,1000; a=np.radians(np.linspace(-37,37,na)); r=np.r_[np.geomspace(1.2 if AFT else 2.2,150,370),np.linspace(150.6,480,430),np.geomspace(482,11000,200)]; X=cam[0]+r[:,None]*np.sin(a); Y=cy0+r[:,None]*np.cos(a); Z,on=ground(X,Y)
    n=mat('steppe'); P=pos(n); xy=n.scl(P,1,1,.6); a1=n.noise(xy,.020,5,.6); a2=n.noise(xy,.16,5,.62); a3=n.noise(xy,1.3,4,.65); a4=n.noise(xy,9,4,.7); tuft=n.vor(xy,1.9); straw=n.mix(n.map(a3,.3,.7),(.255,.190,.085),(.40,.305,.150)); green=n.mix(n.map(a4,.3,.7),(.085,.098,.036),(.150,.160,.064)); soil=n.mix(n.map(a4,.35,.65),(.215,.140,.090),(.34,.235,.155)); mix=n.add(n.mul(a1,.55),n.mul(a2,.45)); c=n.mix(n.map(mix,.40,.62),green,straw); c=n.mix(n.mul(n.map(a2,.56,.72),.55),c,soil); c=n.mix(n.map(tuft,.1,.7,.55,0),c,(.055,.052,.022)); white=n.map(n.noise(xy,.012,4,.6),.66,.72); c=n.mix(n.mul(white,.5),c,(.55,.49,.40)); gu=n.attr('gul'); pth=n.attr('path'); fan=n.attr('fan'); uu=n.attr('mu'); onm=n.map(uu,.98,1.22,1,0); dry=n.mix(n.map(n.noise(n.scl(P,.5,.5,.5),1,5,.7),.3,.7),(.185,.122,.040),(.370,.255,.100)); c=n.mix(n.mul(onm,n.map(a1,.34,.58,.35,.95)),c,dry); nn=n.sep(n.n('NewGeometry',out='Normal')); c=n.mix(n.mul(onm,n.map(n.add(n.mul(nn[0],-.7),n.mul(nn[1],.5)),-.10,.28),.55),c,(.092,.098,.036)); scar=n.mul(onm,n.map(n.add(n.mul(a2,.7),n.mul(n.noise(xy,.05,4,.6),.5)),.66,.74)); wash=n.mix(n.map(a4,.3,.7),(.25,.175,.105),(.40,.295,.195)); c=n.mix(n.mul(scar,.55),c,wash); c=n.mix(n.mul(n.map(fan,.15,.8),n.map(n.add(n.mul(a2,.5),n.mul(a3,.5)),.36,.56),.85),c,wash); c=n.mix(n.mul(gu,.46),c,n.mix(n.map(a3,.3,.7),(.18,.125,.080),(.33,.235,.150))); c=n.mix(n.mul(pth,.55),c,(.43,.320,.200)); trk=n.attr('trk'); c=n.mix(n.map(n.add(trk,n.mul(n.sub(a3,.5),.4)),.18,.50),c,n.mix(n.map(a4,.3,.7),(.50,.33,.19),(.66,.46,.28)))
    slope=n.inv(n.sep(n.n('NewGeometry',out='Normal'))[2]); c=n.mix(n.mul(n.map(slope,.03,.10),n.map(a2,.42,.66),.28),c,n.mix(n.map(a3,.3,.7),(.30,.215,.10),(.44,.33,.155))); h=n.add(n.mul(a3,.32),n.mul(a4,.09),n.mul(tuft,-.30),n.mul(a2,.5)); sh=n.pbr(c,.95,n.bump(h,1.,.75),Specular_IOR_Level=.1,Sheen_Weight=.25,Sheen_Roughness=.5); n.end(hazemix(n,sh,cam)); put(mesh('plain',np.stack([X,Y,Z],-1).reshape(-1,3),grid(nr,na,False,True),dict(trk=on.ravel(),mu=AT['u'].ravel(),gul=AT['gul'].ravel(),path=AT['path'].ravel(),fan=AT['fan'].ravel()),mat=n.m))
    # grass: bent blades gathered in tufts
    def tuft_(name,nb,h,sp,lean,w,seed,m):
        q=np.random.default_rng(seed); S=Soup()
        for i in range(nb):
            a_=q.uniform(0,6.28); d=q.uniform(0,sp); L=h*q.uniform(.5,1.); ln=lean*q.uniform(.4,1.3); t=np.linspace(0,1,5); b=np.array([math.cos(a_),math.sin(a_),0]); s=np.array([-b[1],b[0],0]); wd=np.array([.10,.03,0]); c0=b*d+b*(t[:,None]**1.7)*ln*L+np.array([0,0,1])*(t[:,None]*L*(1-.25*ln*t[:,None]))+wd*(t[:,None]**2)*L*3; ww=w*(1-t**1.5*.92)[:,None]; tw=s*math.cos(q.uniform(0,1.2)); S.add(np.r_[c0-tw*ww,c0+tw*ww],np.array([[j,j+1,j+6,j+5] for j in range(4)]),hh=np.r_[t,t])
        return S.make(name,m)
    def leafmat(name,lo,hi,dry): 
        n=mat(name); r=n.n('ObjectInfo',out='Random'); h=n.attr('hh'); base=n.mix(n.map(r,0,1),lo,hi); c=n.mix(n.map(h,.1,.8),tuple(x*.35 for x in lo),n.mix(n.map(h,.3,1.),base,dry)); sh=n.n('AddShader',{0:n.pbr(n.vm('SCALE',c,Scale=.62),.75,None,Specular_IOR_Level=.2),1:n.n('BsdfTranslucent',{'Color':n.vm('SCALE',c,Scale=.62)})}); n.end(hazemix(n,sh,cam)); return n.m
    G1=leafmat('grass',(.17,.165,.070),(.35,.275,.130),(.60,.49,.28)); G2=leafmat('worm',(.12,.13,.065),(.20,.20,.105),(.27,.26,.150)); G3=leafmat('scrub',(.055,.060,.024),(.105,.095,.040),(.16,.14,.065))
    def field(n,r0,r1,pw=1.): r=r0*(r1/r0)**(g.random(n)**pw); a_=np.radians(g.uniform(-34,34,n)); x=cam[0]+r*np.sin(a_); y=cy0+r*np.cos(a_); z,o=ground(x,y); return x,y,z,o,r
    dens=float(O.get('grass',1.))
    for i in range(4):
        x,y,z,o,r=field(int(9500*dens),2.4,95); k=(o<.12+.3*g.random(len(x)))&(perlin(np.stack([x*.21,y*.21,0*x+i],-1))+.35*g.normal(size=len(x))>-.25); inst(tuft_('grass%d'%i,46,.34,.085,.55,.0021,i,G1),np.stack([x,y,z-.02],-1)[k],g.uniform(0,6.28,k.sum()),(np.exp(g.normal(0,.30,len(x)))*(1+r*.006))[k],name='grass%d'%i)
    for i in range(2):
        x,y,z,o,r=field(int(1500*dens),3.,160); k=(o<.1)&(perlin(np.stack([x*.09,y*.09,0*x+i+4],-1))>.02); inst(tuft_('worm%d'%i,130,.42,.20,.75,.0042,20+i,G2),np.stack([x,y,z-.03],-1)[k],g.uniform(0,6.28,k.sum()),np.exp(g.normal(0,.35,k.sum())),name='worm%d'%i)
    for i in range(3):                                                              # tiny bushes: the size clue
        x,y,z,o,r=field(int(2600*dens),45,900,.75); k=(o<.05)&(perlin(np.stack([x*.018,y*.018,0*x+i+9],-1))+.25*g.normal(size=len(x))>.10); d=np.hypot(x,y); k&=(d>70)|(g.random(len(x))<.25); inst(tuft_('scrub%d'%i,240,.62,.30,.85,.014,40+i,G3),np.stack([x,y,z-.05],-1)[k],g.uniform(0,6.28,k.sum()),np.clip(np.exp(g.normal(0,.5,k.sum())),.4,3.2),name='scrub%d'%i)
    for i in range(3):                                                              # grass and low herbs clothing the slopes
        k_=int(17000*dens); r_=172*np.sqrt(g.random(k_)); a_=g.uniform(np.pi,2*np.pi,k_); x,y=r_*np.cos(a_),r_*np.sin(a_); z,o=ground(x,y); k=(perlin(np.stack([x*.045,y*.045,0*x+i+20],-1))+.35*g.normal(size=k_)>-.18)&(AT['gul']<.5)&(AT['path']<.3)&(o<.1); inst(tuft_('slope%d'%i,70,.42,.34,.8,.012,60+i,(G1,G2,G1)[i]),np.stack([x,y,z-.04],-1)[k],g.uniform(0,6.28,k.sum()),np.exp(g.normal(.0,.45,k.sum())),name='slope%d'%i)
    st=mats.stone('fieldstone',.3); K=[props.pebble('fs%d'%i,st,60+i,.5,14) for i in range(3)]
    for i,k_ in enumerate(K): x,y,z,o,r=field(420,2.6,120); inst(k_,np.stack([x,y,z],-1),g.uniform(0,6.28,len(x)),np.exp(g.normal(-2.2,.55,len(x))),name='fs%d'%i)
    bm=mats.simple('bird',(.03,.028,.03),.9)                                         # a loose flock turning above the top
    for i in range(23):
        w=g.uniform(.25,.8)*g.choice([-1,1]); s=.85; f=np.array([[-.5,0,.0],[.0,.5,0],[.5,0,0]]); v=np.array([[0,.38,0],[0,-.42,0],[.42,.10,w*.42],[.40,-.12,w*.42],[1.02,-.12,w*.30],[-.42,.10,w*.42],[-.40,-.12,w*.42],[-1.02,-.12,w*.30],[.05,-.62,0],[-.05,-.62,0]])*s; me=mesh('bird',v,np.array([[0,1,3],[0,3,2],[2,3,4],[1,0,5],[1,5,6],[5,7,6],[1,8,9]]),mat=bm,smooth=False); t=g.normal(size=2); put(me,(44+t[0]*13,-130+g.normal()*18,50+t[1]*4+t[0]*2.5),(g.normal()*.25,g.normal()*.3,g.uniform(0,6.28)))
    w=bpy.data.worlds.new('sky'); sc.world=w; n=NT(w); d=n.vm('NORMALIZE',n.n('TexCoord',out='Generated')); sk=n.t.nodes.new('ShaderNodeTexSky'); sk.sky_type='MULTIPLE_SCATTERING' if 'MULTIPLE_SCATTERING' in [e.identifier for e in sk.bl_rna.properties['sky_type'].enum_items] else 'NISHITA'; sk.sun_disc=False; sk.sun_elevation=el; sk.sun_rotation=az; sk.altitude=700
    for k_ in ('aerosol_density','dust_density'):
        if hasattr(sk,k_): setattr(sk,k_,1.6)
    s=n.sep(d); up=n.mx(s[2],.0); q=n.vm('SCALE',n.xyz(s[0],s[1],0),Scale=n.m2('DIVIDE',1.,n.add(up,.09))); c1=n.noise(n.scl(n.vm('ADD',q,(3.1,1.7,0)),.34,1.05,1),1,7,.60,.5); c2=n.noise(n.scl(q,1.4,4.6,1),1,5,.6,.8); cl=n.mul(n.map(n.add(n.mul(c1,.75),n.mul(c2,.25)),.47,.70),n.map(up,.02,.14)); sd=n.map(n.vm('DOT_PRODUCT',d,SUNDIR,out='Value'),.55 if DUSK else -.2,1.); cc=n.mix(sd,*(((.30,.17,.20),(2.6,.95,.34)) if DUSK else ((.95,.96,1.),(1.2,1.16,1.1)) if AFT else ((.62,.50,.52),(2.1,1.30,.78)))); base=n.vm('SCALE',sk.outputs[0],Scale=float(O.get('sky',.075 if DUSK else .11))); c=n.mix(n.mul(cl,.72),base,cc); hz=n.mix(n.map(n.vm('DOT_PRODUCT',d,SUNDIR,out='Value'),-.35,.95),HAZE[0],HAZE[1]); c=n.mix(n.m2('EXPONENT',n.mul(up,-13.)),c,hz); n.end(n.n('Background',{'Color':c,'Strength':1.}))
    light('SUN',(0,0,100),power=1.1 if DUSK else 8.5 if AFT else 8.,col=(1.,.40,.14) if DUSK else (1.,.76,.46) if AFT else (1.,.62,.31),size=math.radians(.6)).rotation_euler=Vector(SUNDIR).to_track_quat('Z','Y').to_euler()
    if DUSK: camera(cam,(-22,0,24.5),28); FIN.update(sat=1.,wb=(1.,1.,1.02)); EV=.10
    elif AFT: camera(cam,(-6,0,36.),30,3.2,330.); FIN.update(sat=1.02,wb=(1.07,1.,.90)); EV=-.50
    else: camera(cam,(-22,0,22.5),28); FIN.update(sat=1.04,wb=(1.04,1.,.95)); EV=.10
def cam_woodtest():
    """test bench for the old-timber shader: stacked ends, long faces, raking light"""
    global EV; M=setmats(); S=Soup(); z=0
    for i,h in enumerate((.22,.26,.24,.22)): T=timber(1.5,.24,h-.005,dx=.012,ds=.008,r=.007,wob=.0035,seed=int(O.get('ws',700))+i,ends=10); addT(S,T,None,(-.30+(.06 if i%2 else 0),0,z+h/2)); z+=h
    for i in range(3): T=timber(1.4,.30,.10,dx=.012,ds=.008,r=.006,wob=.003,seed=740+i,ends=10); addT(S,T,AX['y'],(.75+i*.305,-.35,-.05))
    put(S.make('w',M['pine'])); light('AREA',(-1.7,-.75,1.5),(-.1,-.1,.4),26,kelvin(4000),.12,'key'); light('AREA',(1.8,-1.6,1.0),(.4,0,.4),10,kelvin(7500),.8,'fill'); world((.3,.34,.42),.12)
    camera((1.15,-1.45,.92),(.05,-.05,.42),32); FIN.update(wb=(.95,1.,1.1)); EV=.3
# ============================================================ pass 3 cameras
def clearlights():
    for o in list(bpy.data.objects):
        if o.type=='LIGHT': bpy.data.objects.remove(o)
def cam_weave():
    """the folded cloth's weave very close, in the wooden room; key=-1..1 walks the lamp from far left to far right behind it"""
    global EV; O.setdefault('state','b'); O.setdefault('sheen','1.35'); cam_cloth(); clearlights(); h=.42; o=C.objects['ochre']; v=pts(o.data,None)@rotm(0,0,.20).T+np.array(o.location); at=np.array([-.045,-.036]); d=np.hypot(v[:,0]-at[0],v[:,1]-at[1]); z=float(v[d<.02][:,2].max()); T=Vector((*at,z)); k=float(O.get('key',-.55)); a=k*math.radians(82); el=math.radians(float(O.get('low',17.)))
    L=T+.46*Vector((math.sin(a)*math.cos(el),math.cos(a)*math.cos(el),math.sin(el))); light('AREA',tuple(L),tuple(T),float(O.get('kp',2.6)),(1.,.70,.42),.035,'lamp'); light('AREA',(.5,-.9,h+.9),tuple(T),1.6,(.52,.70,1.),.6,'coolfill'); world((.45,.60,1.),.02); el=math.radians(36); p=T+.40*Vector((.12*math.cos(el),-math.cos(el),math.sin(el))); camera(tuple(p),tuple(T),100,9.,.398); FIN.update(wb=(.96,1.,1.10),sat=1.); EV=.45
def drinkmat(name='wine',c=(.060,.010,.012)): n=mat(name); p=n.n('TexCoord',out='Object'); return n.end(n.pbr(c,.045,n.bump(n.mul(n.noise(p,9,2),.0022),1.),Specular_IOR_Level=.6,Coat_Weight=.5,Coat_Roughness=.03))
def disc(name,r,m,n=90): a=np.linspace(0,2*np.pi,n,endpoint=False); return mesh(name,np.r_[np.c_[r*np.cos(a),r*np.sin(a),a*0],[[0,0,0]]],np.array([[n,i,(i+1)%n] for i in range(n)]),mat=m)
class Lay:
    """rests things on what lies below them, like furnish() does"""
    def __init__(s,hf,seed=11): s.hf=hf; s.g=np.random.default_rng(SEED+seed); s.p={}; s.d={}
    def rest(s,m,x,y,yaw=0.,R=None,tilt=0.,spread=0.,tries=1,sc=1.):
        if m.name not in s.p: s.p[m.name]=pts(m,1800); s.d[m.name]=pts(m,60000)
        r,t=settle(s.hf,s.p[m.name]*sc,x,y,rotm(0,0,yaw) if R is None else R,tries,tilt,spread,s.g,s.d[m.name]*sc); put(m,mw=mw(r,t,sc)); return r,t
def soften(l,s=.035):
    """a lamp flame seen from close by should not burn a white hole into the board under it"""
    l=l.data if hasattr(l,'data') else l; l.use_nodes=True; t=l.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputLight'); e=t.nodes.new('ShaderNodeEmission'); f=t.nodes.new('ShaderNodeLightFalloff'); f.inputs['Strength'].default_value=1.; f.inputs['Smooth'].default_value=s; t.links.new(f.outputs['Quadratic'],e.inputs['Strength']); t.links.new(e.outputs[0],o.inputs[0]); return l
def liveflame(L,OL,OF,x,y,yaw,p,s=.03):
    r,t=L.rest(OL,x,y,yaw); f=put(OF,mw=mw(r,t)); f.visible_shadow=False; q=r@np.array([.074,0,.066])+t; soften(light('POINT',tuple(q),power=p,col=(1.,.60,.30),size=.012,name='flame'),s); return r,t
def cam_floor():
    """15 cm above the floor across to the bowls. 1957: dust and one beam. ancient: the morning after, tipped bowls, crumbs, one lamp still lit"""
    global EV; mats.LOD=0 if not OLD else 1; M=setmats(); room(M,OLD,roofgap=False)
    if OLD:
        hf=furnish(M); diggings(M); world((.45,.62,1.),.02); spot((.98,HY+.16,1.80),(.15,-.70,.10),float(O.get('kp',1500)),1.05,col=(1.,.70,.42),seed=2.7); spot((.93,HY+.75,1.62),(1.0,HY+.05,1.2),200,1.9,seed=5.,name='breachback'); light('AREA',(-2.0,-1.9,1.7),(.6,-.6,.1),7.,(.50,.68,1.),1.6,'coolfill'); lamp(M,(1.06,HY+.03,sum(CH[:3])+.03),30,.6); light('AREA',(-2.3,-1.0,.9),(-.4,-1.4,.1),4.5,(1.,.74,.48),.5,'nearfill')
        air(.022,(-3.4,-2.85,-.1),(3.4,2.86,4.4)); motes(2500,(-1.5,-2.2,.03),(2.4,1.6,1.3),r=.0009); camera((-1.18,-2.10,.185),(.18,-.86,.120),35,5.6,1.35); FIN.update(wb=(.92,1.,1.20),sat=.94); EV=.75; return
    hf=HF(-HX,HX,-HY,HY,.01); L=Lay(hf); g=L.g; B=[props.bowl('bowl%d'%i,M['bronze'],i,150,420,dent=.7) for i in range(3)]; J=[props.jug(M['bronze'],'jug0',.24),props.jug(M['bronze'],'jug1',.17,1)]; IS=props.ironstand(M['iron']); CA=[props.cauldron(M['bronze'],'cauldron%d'%i,b,i) for i,b in enumerate((4,2))]; TB=[props.plaintable(M['plain'],'table%d'%i,i) for i in range(3)]; top,fr=props.pagoda(M['tray'],M['inlay'])
    for i,(x,y) in enumerate(((2.42,-1.62),(2.46,-.42))): r,t=L.rest(IS,x,y,i*1.3); hf.stamp(pts(CA[i],40000)+[x,y,t[2]+.245]); put(CA[i],(x,y,t[2]+.245),(0,0,i*.8+.2))
    r,t=L.rest(fr,.98,.30,.42); put(top,mw=mw(r,t)); [L.rest(TB[i],x,y,a) for i,(x,y,a) in enumerate(((-.55,1.25,.3),(1.75,1.55,1.2),(1.75,-1.95,.5)))]
    # the near bowls: one on its side with the last of the drink run out, one upside down, two nested askew, one still standing with dregs
    P=[(-.20,-.93,0,rotm(0,0,.9)@rotm(2.45,0,0)),(.13,-.66,1,rotm(.16,.05,1.)),(.50,-1.02,2,rotm(np.pi,0,.3)),(.44,-.30,0,rotm(0,0,2.)@rotm(.35,0,0)),(-.05,-.20,1,rotm(np.pi-.05,0,.7)),(.90,-.62,2,rotm(0,0,2.)),(.955,-.60,1,rotm(.2,.1,1.)),(1.35,-.95,0,rotm(0,0,.2)@rotm(.25,0,0))]
    bm=props.breadmat(); BR=[props.bread(bm,i) for i in range(3)]; L.rest(BR[0],-.05,-1.03,.3)
    PO=[L.rest(B[k],x,y,R=R,tilt=.10,spread=.01,tries=50) for x,y,k,R in P]; L.rest(J[1],.52,-1.22,R=rotm(0,0,2.6)@rotm(np.pi/2,0,0),tilt=.08,spread=.01,tries=50); L.rest(J[0],1.12,-1.35,.7); r,t=PO[5]; put(disc('dregs',.060,drinkmat('dregs',(.20,.055,.012))),mw=mw(r,t+[0,0,.0225]))
    L.rest(BR[1],.62,-.70,2.,tilt=.2,tries=30); K=[props.pebble('crumb%d'%i,bm,40+i,.0075,14) for i in range(6)]; PK=[pts(k,200) for k in K]
    for i in range(150):                                                              # crumbs, thick near the bread
        c=((-.10,-1.02),(.55,-.74),(.1,-.8))[i%3]; k=i%6; s=float(np.clip(np.exp(g.normal(-.9,.55)),.12,1.5)); R,t=settle(hf,PK[k]*s,c[0]+g.normal()*(.12+.16*(i%3==2)),c[1]+g.normal()*(.09+.16*(i%3==2)),rotm(*g.uniform(0,6,3)),3,.3,.0,g); put(K[k],mw=mw(R,t,s))
    v,q=ball((0,0,0),.0105,12,16); GR=[mesh('grape%d'%i,v*[1,1,1.1],q,mat=mats.simple('grape%d'%i,c,.30,Subsurface_Weight=.3,Subsurface_Radius=(.01,.004,.002))) for i,c in enumerate(((.085,.010,.028),(.13,.02,.03)))]
    for i in range(17): x,y=(.30+g.normal()*.16,-.84+g.normal()*.10); L.rest(GR[i%2],x,y,g.uniform(0,6),sc=g.uniform(.75,1.1))
    d=.004; X,Y=np.meshgrid(np.arange(-.40,.14,d),np.arange(-1.30,-.92,d),indexing='ij'); e=np.hypot((X+.13)/.17,(Y+1.135)/.085)+.42*fbm(np.stack([X*6,Y*6,0*X],-1),3); put(mesh('spill',np.stack([X,Y,-.0030+.0075*np.clip(1.06-e,0,.45)**.6],-1).reshape(-1,3),grid(*X.shape,False,True),mat=drinkmat('spill',(.055,.014,.010))))          # what ran out of the bowl
    OL,OF=props.oillamp(M['clay'],M['flame']); liveflame(L,OL,OF,.23,-1.16,2.9,float(O.get('lamp',6.5)),.05); L.rest(OL,-.30,-.55,1.); L.rest(OL,1.20,-.25,4.)
    world((.35,.48,.85),.035); light('AREA',(-2.2,1.9,3.0),(.3,-.7,.0),float(O.get('dawn',120.)),(.80,.90,1.),1.1,'dawn'); light('AREA',(-1.6,-2.3,1.3),(.3,-.7,.1),3.,(.60,.74,1.),1.2,'fill'); air(.016,(-3.4,-2.85,-.1),(3.4,2.86,5.)); camera((-.86,-2.02,.185),(.20,-.72,.100),35,5.6,1.20); FIN.update(wb=(.95,1.,1.10),sat=.92); EV=.50
def cam_cauldrons():
    """three cauldrons on iron stands against the wall. ancient: state=night (lamps on the floor) or day (soft light from above, full of dark drink)"""
    global EV; mats.LOD=0; M=setmats(); room(M,False); ST=O.get('state','night'); DAY=ST=='day'; hf=HF(-HX,HX,-HY,HY,.01); X,Y,z=dustfloor(M,heap=(9,9)) if OLD else (None,None,None); L=Lay(hf); CA=[props.cauldron(M['bronze'],'cauldron%d'%i,b,i) for i,b in enumerate((4,4,2))]; IS=props.ironstand(M['iron']); w=drinkmat('drink3',(.055,.013,.010)); dk=disc('drinkc',.318,w,120)
    for i,(x,y) in enumerate(((2.42,-1.50),(2.44,-.44),(2.40,.64))):
        r,t=L.rest(IS,x,y,i*1.3); m=mw(rotm(.03*(i-1)*OLD,.02*OLD,i*.8+.2),(x,y,t[2]+.245)); put(CA[i],mw=m)
        if not OLD: put(dk,(x,y,t[2]+.245+.445))
    if not OLD:
        J=[props.jug(M['bronze'],'jug0',.24),props.jug(M['bronze'],'jug2',.30,2,True)]; L.rest(J[0],1.78,-.98,2.6); L.rest(J[1],1.62,.52,2.2); B=props.bowl('bowl',M['bronze'],1,130,380,dent=.5); L.rest(B,1.62,-.70,.3); L.rest(B,1.66,-.30,2.); OL,OF=props.oillamp(M['clay'],M['flame'])
        for x,y,a,p in ((1.72,-1.42,.5,5.),(1.95,.10,2.4,4.),(2.10,1.22,4.,5.)):
            if DAY: L.rest(OL,x,y,a)
            else: liveflame(L,OL,OF,x,y,a,p,.04)
    if DAY: light('AREA',(.9,-.2,3.1),(2.3,-.45,.5),60,(1.,.95,.88),1.3,'roofhole'); light('AREA',(2.55,-.45,3.0),(2.42,-.45,0),16,(.80,.89,1.),.8,'topsoft'); light('AREA',(-1.2,-2.3,1.6),(2.4,-.4,.5),7.,(1.,.80,.58),1.2,'bounce'); world((.6,.7,.9),.05); camera((-.62,-2.40,2.05),(2.33,-.60,.50),50,5.6,3.75); FIN.update(wb=(.97,1.,1.05),sat=.94); EV=.35
    else: light('AREA',(-1.2,-2.2,2.4),(2.4,-.4,.5),4.5,(.48,.64,1.),1.8,'coolfill'); light('AREA',(.4,-1.9,.5),(2.4,-.4,.5),3.2,(1.,.58,.28),.5,'lampside'); world((.30,.42,.85),.015); air(.014,(-3.4,-2.85,-.1),(3.4,2.86,5.)); camera((-.62,-2.38,1.20),(2.36,-.62,.46),50,4.,3.5); FIN.update(wb=(.92,1.,1.18),sat=.90); EV=1.15
def orange(r=.041):
    """a real orange for scale: pores, a slightly flattened shape, the little green star where the stalk was"""
    v,q=ball((0,0,0),1,220,330); a=np.arctan2(v[:,1],v[:,0]); t=np.arccos(np.clip(v[:,2],-1,1)); k=1+.018*perlin(v*1.4+3)+.006*perlin(v*4)-.045*np.exp(-(t/.17)**2)+.010*np.exp(-((t-.30)/.14)**2)*(1+.5*np.cos(a*8))-.012*np.exp(-((np.pi-t)/.10)**2); v=v*k[:,None]*[1,1,.955]*r; n=mat('orange'); p=n.n('TexCoord',out='Object'); w=n.vm('ADD',p,n.vm('SCALE',n.noise(p,300,2,out='Color'),Scale=.0011)); po=n.vor(w,640.); pit=n.map(po,.05,.42,1,0); big=n.noise(p,42,4,.6); c=n.mix(n.map(big,.3,.7),(.72,.175,.010),(.86,.285,.018)); c=n.mix(n.mul(pit,.40),c,(.42,.085,.006)); z=n.sep(p)[2]; c=n.mix(n.map(z,r*.70,r*.95,0,.35),c,(.62,.36,.04)); sc=n.map(n.noise(p,95,5,.7),.64,.72); c=n.mix(n.mul(sc,.55),c,(.40,.20,.06))
    m=n.end(n.pbr(c,n.map(big,.3,.7,.30,.44),n.bump(n.add(n.mul(pit,-.00020),n.mul(n.noise(p,150,3),.00030)),1.),Specular_IOR_Level=.5,Subsurface_Weight=.18,Subsurface_Radius=(.004,.0015,.0004))); o=mesh('orange',v,q,mat=m); a=np.linspace(0,2*np.pi,100,endpoint=False); rr=np.linspace(0,1,14)[:,None]; R=.0052*(1+.42*np.cos(a*5)+.12*np.cos(a*11+1)); X=rr*R*np.cos(a); Y=rr*R*np.sin(a); Z=.955*r*.955+.0004+.0011*np.sin(rr*3)*np.ones_like(X)-.0010*(rr<.25); return o,mesh('calyx',np.stack([X,Y,Z],-1).reshape(-1,3),grid(14,100,True,True),mat=mats.simple('calyx',(.10,.115,.035),.8))
def wear(me,k=.62):
    """rub a broken stone round, as a river or many hands would"""
    v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); s=v.std(0); u=v/s; l=np.linalg.norm(u,axis=1); u*=((l/l.mean())**-k)[:,None]; me.vertices.foreach_set('co',(u*s).astype(np.float32).ravel()); me.update()
def cam_stonemacro():
    """packing stones the size of a fist, and one orange among them for scale"""
    global EV; M=setmats(); g=np.random.default_rng(SEED+8); st=mats.stone('stonem',.42); d=.0025; hf=HF(-.55,.55,-.45,.75,d); xs=np.arange(-.55,.5501,d); ys=np.arange(-.45,.7501,d); X,Y=np.meshgrid(xs,ys,indexing='ij'); Z=-.03+.018*fbm(np.stack([X*5,Y*5,0*X],-1),4)+.22*ss(Y,-.05,.75); put(mesh('earth',np.stack([X,Y,Z],-1).reshape(-1,3),grid(*X.shape,False,True),mat=M['clay2'])); hf.h[:]=Z[:hf.h.shape[0],:hf.h.shape[1]]
    K=[props.pebble('stone%d'%i,st,i+20,.041,74) for i in range(9)]; [wear(k) for k in K]; P=[pts(k,900) for k in K]; D=[pts(k,None) for k in K]
    def lay(k,x,y,s,tr=22): q=np.linalg.qr(g.normal(size=(3,3)))[0]; q*=np.sign(np.linalg.det(q)); R,t=settle(hf,P[k]*s,x,y,q,tr,.5,.02,g,D[k]*s); put(K[k],mw=mw(R,t,s)); return t
    for i in range(205): lay(i%9,g.uniform(-.48,.48),g.uniform(-.36,.70),float(np.clip(np.exp(g.normal(-.02,.16)),.70,1.35)))
    o,cx=orange(); a=pts(o,2500); r=rotm(.62,.32,.3); x0,y0=.030,-.030; best=None
    for i in range(90):
        x,y=x0+g.normal()*.03,y0+g.normal()*.03; z=hf.drop(a@r.T+[x,y,0]); 
        if best is None or z<best[0]: best=(z,x,y)
    z,x,y=best; put(o,mw=mw(r,(x,y,z))); put(cx,mw=mw(r,(x,y,z))); hf.stamp(pts(o,None)@r.T+[x,y,z]); print('orange',x,y,z)
    for i in range(16): lay((i*4)%9,x+(.105+.10*g.random())*g.choice([-1,1]),y+g.normal()*.05-.02,float(g.uniform(.75,1.1)))
    c=Vector((x+.012,y,z)); light('AREA',(-.62,-.10,.52),tuple(c),13.,(1.,.72,.44),.085,'lamp'); light('AREA',(.7,-.8,.8),tuple(c),5.,(.55,.72,1.),.7,'coolfill'); light('AREA',(.55,.55,.6),tuple(c),2.2,kelvin(2700),.12,'back'); world((.45,.58,.85),.04); camera(tuple(c+Vector((.10,-.70,.42))),tuple(c),85,7.1,None); sc.camera.data.dof.focus_distance=.79; FIN.update(wb=(.94,1.,1.12)); EV=.55
def cam_rings():
    """the sawn-off and weathered end of one juniper log: its years"""
    global EV; M=setmats(); S=Soup(); g=np.random.default_rng(3); z=-.33
    for i,r in enumerate((.158,.162,.150)):
        T=timber(1.7,2*r,2*r*.97,dx=.010 if i==1 else .02,ds=.0045 if i==1 else .012,r=r*.82,wob=.014,adze=.004,seed=505+i,pith=(.016,-.012) if i==1 else (.02,.01),rag=(.0,.0014),ends=70 if i==1 else 16); addT(S,T,AX['y']@rotm(0,0,np.pi),((g.normal()*.01),.85+(.05 if i!=1 else 0),z+r)); z+=2*r*.985
    for i,r in enumerate((.15,.155)): T=timber(2.6,2*r,2*r,dx=.02,ds=.012,r=r*.8,wob=.014,adze=.004,seed=560+i,pith=(0,0)); addT(S,T,None,(0,.47,-.17+i*.32))
    put(S.make('logs',mats.wood('ringwood',(.40,.235,.135),(.165,.072,.036),(.10,.045,.02),ringw=.0026,grey=.45,dust=.16,grime=.15,knots=0,checks=1.15,rough=.85,tool=.05,vary=.12,bark=0.,film=0.,stain=.06))); put(mesh('backing',[[-2,.62,-1],[2,.62,-1],[2,.62,1.4],[-2,.62,1.4]],np.array([[0,1,2,3]]),mat=mats.simple('backing',(.03,.02,.014),.95),smooth=False))
    light('AREA',(-.72,-.34,.50),(.0,.0,.14),10.,(1.,.72,.44),.06,'lamp'); light('AREA',(.8,-1.0,.6),(0,0,.14),3.2,(.55,.72,1.),.6,'coolfill'); world((.45,.58,.85),.035); camera((.30,-1.36,.27),(.022,.0,.145),100,8.,1.40); FIN.update(wb=(.93,1.,1.14)); EV=.55
def cam_roof():
    """up into the pitched roof from the floor: stacked cross beams, roof timbers, the gable"""
    global EV; mats.LOD=0; M=setmats(); room(M,False,fine=.75); lk=float(O.get('kp',1.)); light('SPOT',(1.75,-1.55,.75),(.25,.55,3.75),power=900*lk,col=(1.,.70,.42),size=.04,spot_size=1.30,spot_blend=1.,name='lampbeam'); light('AREA',(-2.5,-1.9,.9),(-.6,.3,3.6),5*lk,(1.,.62,.33),.25,'lamp2'); light('AREA',(-2.4,1.6,2.0),(1.,0,3.8),5.,(.52,.70,1.),1.4,'coolfill'); world((.40,.52,.8),.02)
    if OLD: air(.010,(-3.4,-2.85,-.1),(3.4,2.86,4.4))
    camera((-1.95,-.62,.70),(.50,.16,3.62),20,5.6,3.2,roll=.0); FIN.update(wb=(.92,1.,1.18),sat=.93); EV=.95
def cam_parts():
    """the inlaid table taken apart: top, three legs, four frame pieces, four handles, fourteen struts, in rows, from straight above"""
    global EV; O.setdefault("aged",".12"); M=setmats(); g=np.random.default_rng(SEED+2); rec=[]
    class Rec(Soup):
        def add(s,v,q=None,t=None,uv=None,**at): rec.append((s,v,q,t,uv,at)); return Soup.add(s,v,q,t,uv,**at)
    props.Soup=Rec; props.pagoda(M['tray'],M['inlay']); props.Soup=Soup; first=rec[0][0]; A_=[r for r in rec if r[0] is first]; R_=[r for r in rec if r[0] is not first]; S=Soup(); y=-1.7
    for i in range(9): w=g.uniform(.34,.44); T=timber(5.6,w-.006,.12,dx=.014,ds=.010,r=.006,wob=.0025,seed=180+i); addT(S,T,AX['x'],(0,y+w/2,-.06)); y+=w
    put(S.make('floor',mats.wood('partsfloor',(.150,.092,.052),(.070,.038,.020),(.04,.02,.01),grey=.30,dust=.16,grime=.8,rough=.7,dustcol=(.20,.155,.11))))
    def part(name,L_,n,a,x,y,turn,mt):
        n,a=np.array(n,float),np.array(a,float); Rm=np.stack([a,np.cross(n,a),n])@np.eye(3); s=Soup(); V=np.concatenate([r[1] for r in L_])@Rm.T; Z=rotm(0,0,turn+g.normal()*.012); V=V@Z.T; c=(V.min(0)+V.max(0))/2
        for (_,v,q,t,uv,at) in L_: s.add((v@Rm.T)@Z.T-[c[0],c[1],V[:,2].min()],q,t,uv,**at)
        put(s.make(name,mt),(x+g.normal()*.004,y+g.normal()*.004,.0045 if OLD else .001))
    Q=np.pi/2; part('top',A_,(0,0,1),(1,0,0),-.90,.30,0,mats.wood('traytop',(.205,.112,.056),(.088,.042,.021),(.05,.02,.01),ringw=.0030,dust=.10,grime=.5,knots=0,checks=.7,rough=.45,tool=.15,gloss=.15,stain=.3,dustcol=(.20,.155,.11))); bx=[R_[0],R_[1],R_[2],R_[3]]; mo=R_[4:8]; nm=((0,-1,0),(-1,0,0),(0,1,0),(1,0,0)); al=((1,0,0),(0,-1,0),(-1,0,0),(0,1,0))
    for i in range(4): part('frame%d'%i,[bx[i],mo[i]],nm[i],al[i],.93,.66-i*.115,0,M['inlay'])
    for i in range(4): part('handle%d'%i,[R_[8+i]],(0,0,1),(0,1,0),.395,.62-i*.150,Q,M['inlay'])
    k=12; an=(-2.2,-.94,Q); xs=np.linspace(-1.12,1.12,6); ni=0; T_=(((-.372,-.386),(-.050,-.388)),((.050,-.388),(.372,-.386)),((-.345,.388),(.345,.388))); LG=((-.255,-.30),(.255,-.30),(0,.30))
    for i in range(3):
        part('leg%d'%i,R_[k:k+15],(math.sin(an[i]),-math.cos(an[i]),0),(0,0,1),-.30+i*.235,.31,Q,M['inlay']); k+=15
        for j in range(2): tx,ty=T_[i][j]; e=math.atan2(ty-LG[i][1],tx-LG[i][0]); part('strut%d'%ni,R_[k:k+3],(math.sin(e),-math.cos(e),0),(0,0,1),xs[ni],-.435,Q,M['inlay']); k+=3; ni+=1
    for j in range(8): r=R_[k+j]; side=j>=4; sx=-1 if j<6 else 1; n_=((0,-1 if j<2 else 1,0) if not side else (sx,0,0)); a_=((1,0,0) if j<2 else (-1,0,0)) if not side else (0,sx,0); part('tree%d'%j,[r],n_,a_,.62+(j%4)*.205,.165-(j//4)*.185,0,M['inlay'])
    print('parts',len(R_)==k+8)
    light('AREA',(-2.0,1.35,1.9),(0,0,0),62,(1.,.86,.68),.75,'soft'); light('AREA',(1.6,-.9,2.4),(0,0,0),12,(.70,.83,1.),1.4,'coolfill'); world((.6,.7,.85),.05); camera((0,-.0,2.76),(0,.0001,0),35); FIN.update(wb=(.97,1.,1.06),sat=1.0,vig=.25); EV=.95
# ============================================================ render
CAMS={k[4:]:v for k,v in list(globals().items()) if k.startswith('cam_')}
CAMS[CAM]()
r=sc.render; r.resolution_x,r.resolution_y,r.resolution_percentage=W,H,100; cy.samples=SPP; cy.use_adaptive_sampling=True; cy.adaptive_threshold=float(O.get('noise',.02)); cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.denoising_input_passes='RGB_ALBEDO_NORMAL'; cy.denoising_quality=O.get('dq','HIGH' if O.get('dev') else 'BALANCED'); cy.seed=SEED
BN=int(O.get('bounces',3))
for k,v in dict(max_bounces=BN+2,diffuse_bounces=BN,glossy_bounces=min(BN,3),transmission_bounces=4,transparent_max_bounces=12,sample_clamp_indirect=6.,sample_clamp_direct=0.,caustics_reflective=False,caustics_refractive=False,blur_glossy=.6).items(): setattr(cy,k,v)
if O.get('dev')=='OPTIX':
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices(); [setattr(d,'use',d.type!='CPU') for d in p.devices]; cy.device='GPU'
if 'crop' in O: x0,x1,y0,y1=map(float,O['crop'].split(',')); r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0,x1,1-y1,1-y0
if O.get('plain'): 
    n=mat('p'); bpy.context.view_layer.material_override=n.end(n.n('BsdfDiffuse'))
vl=bpy.context.view_layer; vl.use_pass_z=True; vl.use_pass_mist=False
if O.get('exr')=='1': vl.cycles.denoising_store_passes=True
r.film_transparent=False; r.use_persistent_data=False; T1=time.time(); P1=time.process_time()
if O.get('blend'): bpy.ops.wm.save_as_mainfile(filepath=O['blend'])
bpy.ops.render.render(); T2=time.time(); im=bpy.data.images['Render Result']; s=r.image_settings; base=os.path.abspath(OUT); tmp=base+'.lin.exr'
if O.get('exr')=='1': s.media_type='MULTI_LAYER_IMAGE'; s.file_format='OPEN_EXR_MULTILAYER'; s.color_depth='16'; s.exr_codec='DWAA' if O.get('small') else 'ZIP'; im.save_render(os.path.splitext(base)[0]+'.exr')
s.media_type='IMAGE'; s.file_format='OPEN_EXR'; s.color_mode='RGB'; s.color_depth='32'; im.save_render(tmp); bpy.ops.wm.read_factory_settings(use_empty=True); a=load(tmp); os.remove(tmp) if not O.get('keep') else None; save(finish(a,EV+float(O.get('ev',0)),seed=SEED,**FIN),base,LOOK)
print('DONE %s %dx%d %dspp build %.0fs render %.0fs cpu %.0fs'%(CAM,W,H,SPP,T1-T0,T2-T1,time.process_time()-P1),flush=True)
