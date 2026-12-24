"""Vessels, tables, lamps. Metres. Each function returns a mesh (instance it freely)."""
from kit import *
import mats
def petals(t,a,N=16,tiers=((0.02,.52,0),(.20,.80,.5),(.46,1.,0))):
    """relief 0..1 of overlapping petals: t radial 0..1, a angle"""
    H=np.zeros_like(t); E=np.zeros_like(t)
    for (t0,t1,o) in tiers:
        x=(t-t0)/(t1-t0); f=((a/(2*np.pi)*N+o+.5)%1-.5)*2; xx=np.clip(x,0,1); w=np.clip(np.sqrt(np.clip(1-((xx-.52)/.48)**2,0,1))*np.where(xx<.52,.90+.0*xx,.94),0,1); w=np.where(xx<.52,np.maximum(w,.62+.5*xx),w); w=np.where((x<0)|(x>1),0,w)
        q=np.clip(1-(f/np.maximum(w,1e-3))**2,0,1)*(w>.02); h=np.sqrt(q)*(.55+.45*np.sin(np.pi*np.clip(xx*.9+.1,0,1))); rib=.22*np.exp(-(f/.07)**2)*ss(xx,0,.1)*(1-ss(xx,.55,.85))*(q>0); on=q>.0; H=np.where(on,np.maximum(h*.93+rib*.5+.05,0),H)
    from scipy.ndimage import gaussian_filter; k=H.shape[1]/512; return gaussian_filter(H,(1.5*H.shape[0]/230,1.6*k),mode=('nearest','wrap'))
def bowl(name,mat,seed=0,nr=240,na=640,R=.11,H=.062,dent=1.,N=16):
    """petalled omphalos bowl, 22 x 7 cm"""
    g=np.random.default_rng(seed); R=R*(1+.05*g.uniform(-1,1)); H=H*(1+.09*g.uniform(-1,1)); r=np.r_[np.linspace(0,.98,nr-14),np.linspace(.983,1,14)]*R; a=np.linspace(0,2*np.pi,na,endpoint=False); rr,aa=np.meshgrid(r,a,indexing='ij'); u=rr/R
    om=.0135*(1-ss(u,.015,.205))+.0008*np.exp(-(u/.05)**2); base=np.where(u<.27,0,H*((np.clip(u-.27,0,1)/.73)**1.75)); base=base+.0016*np.exp(-((u-.232)/.013)**2)+.0015*np.exp(-((u-.272)/.012)**2)
    lip=.0035*ss(u,.955,1.); t=(u-.285)/(.90-.285); rel=petals(t,aa,N)*.0042*ss(t,0,.05); bead=.0011*np.exp(-((u-.925)/.007)**2)
    z=om+base-lip*.0; out=rel+bead                                                    # petals bulge outwards, hollow inside
    tan=np.gradient(z,axis=0)/np.gradient(rr,axis=0); nx=-tan/np.sqrt(1+tan**2); nz=1/np.sqrt(1+tan**2); nx=np.clip(nx,-1,1)
    P_=np.stack([rr*np.cos(aa)*14+g.uniform(0,9),rr*np.sin(aa)*14,aa*0+seed],-1); d=dent*(.0024*perlin(P_)*ss(u,.2,.9)+.0006*perlin(P_*3.3)*ss(u,.25,.5)); ov=1+dent*g.uniform(.006,.024)*np.cos(2*aa+g.uniform(0,6))*u**2
    def S(off): R2=(rr+nx*off)*ov; return np.stack([R2*np.cos(aa),R2*np.sin(aa),z+nz*off+d],-1)
    th=.0013*(1+.8*ss(u,.95,1)); A=S(-out-th/2); B=S(-out*.92+th/2); n=len(r); v=np.r_[B.reshape(-1,3),A.reshape(-1,3)]; q=np.r_[grid(n,na,True),grid(n,na,True,True,n*na)]; j=np.arange(na); j1=(j+1)%na; e=(n-1)*na; q=np.r_[q,np.stack([e+j,n*na+e+j,n*na+e+j1,e+j1],-1)]
    v[:,2]-=v[:,2].min(); return mesh(name,v,q,mat=mat)
def pts(me,n=4000,seed=0):
    v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3).astype(float); 
    if n and len(v)>n: v=v[np.random.default_rng(seed).choice(len(v),n,False)]
    return v
def soupring(S,R,r,c,nrm='z',seg=40,m=10,M=None): v,q=ring(R,r,seg,m,(0,0,0),nrm); v=(v if M is None else v@M.T)+np.array(c); S.add(v,q)
def bigbowl(mat,name='ringbowl',hang=False):
    """plain bowl with ring handles"""
    S=Soup(); v,q,_=lathe(shell(spline([(0,0),(.05,.001),(.11,.018),(.150,.055),(.155,.082),(.162,.090)],70),.0022),160); S.add(v,q)
    for s in (-1,1):
        P=np.array([[s*.158,y,.078+.004*math.cos(y*30)] for y in np.linspace(-.055,.055,16)]); w,q,t,_=tube(P,.0065+.0030*np.cos(np.linspace(-1,1,16)*9.4)**2,14); S.add(w,q,t)
        if hang and s>0: soupring(S,.036,.0042,(.200,0,.078),'z')
        else: soupring(S,.036,.0042,(s*.175,0,.050),'x',M=rotm(0,s*.45,0))
        for y in (-.028,0,.028): w,q=ball((s*.166,y,.078),.009); S.add(w,q)
    return S.make(name,mat)
def cauldron(mat,name='cauldron',bulls=4,seed=0):
    S=Soup(); g=np.random.default_rng(seed); pr=spline([(0,0),(.12,.006),(.26,.055),(.365,.17),(.395,.30),(.36,.41),(.295,.465),(.275,.485),(.283,.500),(.325,.512)],120)
    def fn(v): a=np.arctan2(v[:,1],v[:,0]); return v*(1+.012*perlin(v*[5,5,5]+seed)[:,None])*[1+.01*g.random(),1,1]
    v,q,_=lathe(shell(pr,.004),200,fn); S.add(v,q); v,q=ring(.325,.0065,120,12,(0,0,.514)); S.add(v,q)
    for i in range(bulls):
        a=i*2*np.pi/bulls+.5; M=rotm(0,0,a); T=np.array([.292*math.cos(a),.292*math.sin(a),.47])
        def ad(v,q,t=None): S.add(v@M.T+T,q,t)
        P=np.array([[.012-.9*y*y-.02*abs(y),y,.005-.30*abs(y)] for y in np.linspace(-.105,.105,30)]); P[:,0]=np.sqrt(np.maximum(.31**2-P[:,1]**2,0))-.292+.006; P[:,2]=-.012+.0*P[:,1]; w=.030-.10*abs(P[:,1])*.12+.006*np.cos(P[:,1]*60); sec=np.stack([circ(1,14,.007,x,3) for x in w]); ad(*[x for x in sweep(P,sec)[:3]])   # wing plate
        for y in np.linspace(-.09,.09,13): v,q=ball((np.sqrt(.31**2-y*y)-.280,y,-.012),1,8,10); v=(v-[np.sqrt(.31**2-y*y)-.280,y,-.012])*[.004,.0035,.022]+[np.sqrt(.31**2-y*y)-.280,y,-.012]; ad(v,q)
        for (c,s) in (((.030,0,.030),(.026,.021,.023)),((.053,0,.030),(.020,.014,.0135)),((.020,0,.012),(.020,.020,.030)),((.066,0,.029),(.009,.0125,.011)),((.036,.0195,.036),(.006,.004,.006)),((.036,-.0195,.036),(.006,.004,.006))): v,q=ball((0,0,0),1,14,18); ad(v*s+c,q)
        for y in (-1,1): P=spline([(.024,y*.014,.045),(.026,y*.034,.052),(.032,y*.043,.066),(.040,y*.038,.078)],18); ad(*tube(P,np.linspace(.0062,.0018,18),10)[:3]); P=spline([(.018,y*.018,.036),(.016,y*.034,.034),(.014,y*.042,.028)],8); ad(*tube(P,np.linspace(.004,.0065,8)*np.r_[np.ones(7),.3],8)[:3])
        v,q=ring(.046,.0055,48,12,(0,0,0),'y'); v=v@rotm(0,.25,0).T@rotm(0,0,np.pi/2).T; ad(v+[-.020+.045,0,-.046],q)
    return S.make(name,mat)
def ironstand(mat,name='ironstand',h=.34,R=.30):
    S=Soup(); 
    for z,rr in ((h,R),(h*.36,R*.80)): v,q=ring(rr,.011,72,8,(0,0,z)); v[:,2]=(v[:,2]-z)*(1.5 if z==h else .8)+z; S.add(v,q)
    for i in range(3):
        a=i*2*np.pi/3+.3; c,s=math.cos(a),math.sin(a); P=spline([(R,h),(R*.99,h*.75),(R*.90,h*.45),(R*.93,h*.15),(R*1.07,.02),(R*1.20,.012)],36); Q=np.stack([P[:,0]*c,P[:,0]*s,P[:,1]],-1); v,q,t,_=sweep(Q,circ(1,14,.021,.009,4),up=(c,s,0)); S.add(v+.0012*fbm(v*60,2)[:,None],q,t)
        for z in (h,): v,q=ball((R*1.03*c,R*1.03*s,z),.014,10,12); S.add(v,q)
    return S.make(name,mat)
def jug(mat,name='jug',h=.24,seed=0,long=False):
    """round-mouthed or trefoil jug, or the long sieve-spouted kind"""
    S=Soup(); k=h/.24; pr=spline([(0,0),(.036,.001),(.047,.006),(.082,.050),(.092,.095),(.072,.140),(.040,.163),(.034,.180),(.038,.215),(.050,.240)],110)*k
    def fn(v):
        if long: return v
        a=np.arctan2(v[:,1],v[:,0]); u=ss(v[:,2]/h,.78,1.); f=1+u*(.22*np.cos(3*a)+.12*np.cos(a)); v=v.copy(); v[:,:2]*=f[:,None]; v[:,2]+=u*.012*np.cos(a)*k; return v
    v,q,_=lathe(shell(pr,.0018*k),128,fn); S.add(v,q)
    for z,rr in ((.163,.0415),(.171,.037)): v,q=ring(rr*k,.0022*k,96,8,(0,0,z*k)); S.add(v,q)
    P=spline([(-.044,0,.236),(-.066,0,.258),(-.100,0,.238),(-.112,0,.180),(-.103,0,.125),(-.086,0,.108)],50)*k; w=np.interp(np.linspace(0,1,50),[0,.2,.7,1],[.018,.011,.010,.015])*k; v,q,t,_=sweep(P,np.stack([circ(1,16,x,.0034*k,4) for x in w]),up=(0,0,1)); S.add(v,q,t)
    for y in (-1,1): v,q=ball((-.050*k,y*.017*k,.243*k),.0085*k,12,16); S.add(v,q)
    if long:
        P=spline([(.075,0,.11),(.13,0,.145),(.20,0,.20),(.26,0,.262)],50)*k; sec=[]; 
        for i in range(50): a=np.linspace(-.15,np.pi+.15,20); R=.021*k*(1+.25*(i/49)**4); o=np.stack([-np.cos(a)*R,-np.sin(a)*R+.008*k],-1); sec.append(np.r_[o,o[::-1]*.90+[0,.0008]])
        v,q,t,_=sweep(P,np.stack(sec),up=(0,0,1),cap=False); S.add(v,q)
    return S.make(name,mat)
# ---------- inlay art: symmetric mazes, hooks, diamonds, squares (no rotating-cross motifs)
def inlayart(W=4096,H=512,seed=5):
    from PIL import Image,ImageDraw
    s=2; im=Image.new('L',(W*s,H*s),0); d=ImageDraw.Draw(im); g=np.random.default_rng(seed); x=0; P=H*s; order=['maze','dia','hook','sq','maze2','lat','key','dia2']; i=0
    def frame(x0): d.rectangle([x0+P*.035,P*.05,x0+P*.965,P*.95],outline=255,width=int(P*.022)); d.rectangle([x0+P*.085,P*.10,x0+P*.915,P*.90],outline=255,width=int(P*.010))
    while x<W*s:
        k=order[i%8]; i+=1; frame(x); a=x+P*.13; b=P*.145; Z=P*.74; Y=P*.71; n=0
        def box(u0,v0,u1,v1,f=255): d.rectangle([a+u0*Z,b+v0*Y,a+u1*Z,b+v1*Y],fill=f)
        if k in('maze','maze2'):
            m=13; w=1/m                                                            # mirrored rectangular labyrinth
            for t in range(0,6,2):
                o=t*w; e=1-o; box(o,o,e,o+w); box(o,e-w,e,e); box(o,o,o+w,e); box(e-w,o,e,e)
                gx=(.5-w/2) if k=='maze' else (o+2*w); top=(t//2+(k=='maze2'))%2
                if t<5: box(gx,o if top else e-w,gx+w,o+w if top else e,0); box(gx+w*(2 if gx<.5 else -2),(o+w) if not top else (e-2*w),gx+w*(3 if gx<.5 else -1),(o+2*w) if not top else (e-w))
            box(.5-w/2,.5-w/2,.5+w/2,.5+w/2)
        elif k in('dia','dia2'):
            m=3 if k=='dia' else 2
            for p in range(m):
                for q in range(m):
                    cx=a+(p+.5)/m*Z; cy=b+(q+.5)/m*Y
                    for r,f in ((.48,255),(.36,0),(.25,255),(.12,0)): rx=r*Z/m; ry=r*Y/m; d.polygon([(cx-rx,cy),(cx,cy-ry),(cx+rx,cy),(cx,cy+ry)],fill=f)
        elif k=='sq':
            m=7
            for p in range(m):
                for q in range(m):
                    if (p+q)%2==0: box(p/m,q/m,(p+1)/m,(q+1)/m)
                    else: box((p+.36)/m,(q+.36)/m,(p+.64)/m,(q+.64)/m)
        elif k=='lat':
            m=6
            for p in range(-m,m*2):
                for sg in (0,1): u=p/m*Z; d.line([(a+(u if sg==0 else Z-u),b),(a+(u+Y if sg==0 else Z-u-Y),b+Y)],fill=255,width=int(P*.020))
            d.rectangle([x+P*.1,P*.10,a-2,P*.90],fill=0); d.rectangle([a+Z+2,P*.10,x+P*.9,P*.90],fill=0); d.rectangle([x+P*.085,P*.10,x+P*.915,P*.90],outline=255,width=int(P*.010))
        elif k=='hook':
            for p in range(3):
                for q in range(2):                                                 # mirrored pairs of hooks
                    u=p/3+.02; v=q/2+.02; w=.045; W2=.29; V2=.45; box(u,v,u+W2,v+w); box(u,v,u+w,v+V2); box(u+W2-w,v,u+W2,v+V2); box(u+w*2,v+V2-w,u+W2-w*2,v+V2); box(u+W2/2-w/2,v+w*3,u+W2/2+w/2,v+V2)
        else:
            m=5
            for q in range(m): 
                v=q/m
                for p in range(4): u=p/4; box(u,v,u+.25,v+.035); box(u+.02,v+.035,u+.06,v+.14); box(u+.10,v+.10,u+.23,v+.14); box(u+.19,v+.07,u+.23,v+.14)
        x+=P
    im=im.resize((W,H),Image.LANCZOS); a=(np.asarray(im,np.float32)/255).copy(); a[:,W-H:]=0; a[:,W-H:]=rosette(H); a=a[::-1]; bi=bpy.data.images.new('inlay',W,H,alpha=False,float_buffer=False); bi.colorspace_settings.name='Non-Color'; bi.pixels.foreach_set(np.repeat(a[...,None],4,2).ravel()); bi.pack(); return bi
def rosette(N=1024):
    y,x=np.mgrid[-1:1:N*1j,-1:1:N*1j]; r=np.hypot(x,y); a=np.arctan2(y,x); m=np.zeros_like(r)
    for (r0,r1) in ((.93,.97),(.50,.53),(.86,.875)): m=np.maximum(m,(r>r0)&(r<r1))
    m=np.maximum(m,((abs(((a/(2*np.pi)*16)%1)-.5)<.5*np.sqrt(np.clip(1-((r-.69)/.15)**2,0,1))*.8)&(r>.54)&(r<.85))); m=np.maximum(m,((abs(((a/(2*np.pi)*8)%1)-.5)<.5*np.sqrt(np.clip(1-((r-.28)/.2)**2,0,1))*.85)&(r<.49)&(r>.08))); m=np.maximum(m,r<.06); return m
def inlaid(name,img,aged=0.,dust=.1,su=1.,sv=1.):
    def f(n,c,k):
        uv=n.n('UVMap'); u=n.vm('MULTIPLY',uv,(su,sv,1)); wob=n.vm('SCALE',n.vm('SUBTRACT',n.noise(uv,40,2,out='Color'),(.5,.5,.5)),Scale=.0022); t=n.n('TexImage',{'Vector':n.vm('ADD',u,wob)},image=img,interpolation='Cubic'); a=n.map(t,.40,.60); lo=n.map(n.noise(uv,55,3),.70 if aged<.5 else .60,.74 if aged<.5 else .64); a2=n.mul(a,n.inv(lo)); dk=n.mix(n.map(k['fib2'],.35,.7),(.060,.022,.010),(.13,.050,.022)); dk=n.mix(aged,dk,(.035,.022,.015)); e=n.mul(a,n.inv(a),4.)
        c=n.mix(a2,c,dk); c=n.mix(n.mul(a,lo),c,(.02,.013,.008)); c=n.mix(n.mul(e,.75),c,(.018,.010,.006)); return c,n.add(n.mul(e,-.0012),n.mul(a,lo,-.0018))
    e,l=((.66,.45,.22),(.50,.30,.125)) if aged<.5 else ((.33,.21,.115),(.20,.115,.06))
    return mats.wood(name,e,l,(.22,.10,.04),ringw=.0016,dust=dust,grime=.45,knots=0,checks=.5+aged*.6,rough=.40+.25*aged,tool=.10,vary=.12,inlay=f,stain=.35,gloss=.15*(1-aged),bumpk=.8)
def plank(L,w,h,seed,**k): return timber(L,w,h,**{**dict(dx=.012,ds=.008,r=.0025,wob=.0010,adze=.00035,seed=seed),**k})
def withuv(S,v,q,t,uv,seed,wax=0,edge=0.):
    """add a carved part: wood coordinate runs along the given axis"""
    g=np.random.default_rng(seed); o=g.uniform(.04,.12,3); w=np.stack([v[:,wax]+g.uniform(0,40),v[:,(wax+1)%3]+o[0],v[:,(wax+2)%3]+o[1]],-1); S.add(v,q,t,uv,wc=w,edge=np.full(len(v),edge),end=0.,rnd=g.random())
def plate(outline,th,bev=.0016,holes=(),uvs=(1,1),nr=5):
    """flat fretwork piece from 2-d outlines (x,z), thickness along y"""
    cu=bpy.data.curves.new('p','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=th/2-bev; cu.bevel_depth=bev; cu.bevel_resolution=2
    for o in (outline,*holes): s=cu.splines.new('POLY'); s.points.add(len(o)-1); s.points.foreach_set('co',np.c_[np.asarray(o),np.zeros(len(o)),np.ones(len(o))].astype(np.float32).ravel()); s.use_cyclic_u=True
    ob=bpy.data.objects.new('p',cu); bpy.context.scene.collection.objects.link(ob); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); bpy.data.objects.remove(ob); me.calc_loop_triangles(); v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3).astype(float); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); bpy.data.meshes.remove(me)
    o=np.asarray(outline); v[:,0]=np.clip(v[:,0],o[:,0].min()-bev,o[:,0].max()+bev); v[:,1]=np.clip(v[:,1],o[:,1].min()-bev,o[:,1].max()+bev)      # sharp folds can throw bevel spikes
    return np.stack([v[:,0],-v[:,2],v[:,1]],-1),t.reshape(-1,3)
def ribbon(P,w):
    """outline of a band of width w along 2-d polyline"""
    P=np.asarray(P,float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; N=np.stack([-T[:,1],T[:,0]],-1); w=np.broadcast_to(w,(len(P),))[:,None]/2; return np.r_[P+N*w,(P-N*w)[::-1]]
def pagoda(top,box,name='pagoda'):
    """inlaid three-legged table with openwork struts. Width along x .78, depth y .80; returns [(mesh)]"""
    W,D,Z=.78,.80,.62; A=Soup(); B=Soup()
    for i,(c,w) in enumerate(((-.2535,.247),(-.0055,.246),(.2475,.257))): T=plank(W-.05,w,.016,40+i,pith=(.02,-.16)); addT(A,T,None,(0,c,Z+.012))               # walnut tray boards
    def bar(L,w,h,M,t,seed):
        T=plank(L,w,h,seed); v=T['v']; uv=np.stack([v[:,0]/h/8*1.0+seed*.125,v[:,2]/h+.5],-1); B.add(v@np.asarray(M).T+np.asarray(t),T['q'],None,uv,wc=T['wc'],edge=T['edge'],end=T['end'],rnd=T['rnd'])
    h=.062
    for s in (-1,1): bar(W,.022,h,AX['x'],(0,s*(D/2-.011),Z),1+s); bar(D-.044,.022,h,AX['y'],(s*(W/2-.011),0,Z),5+s)
    for s in (-1,1):                                                              # raised moulding round the tray
        for ax,L,t in (('x',W+.006,(0,s*(D/2-.010),Z+h/2+.004)),('y',D-.03,(s*(W/2-.010),0,Z+h/2+.004))): T=plank(L,.027,.011,60+s+(ax=='y')*3); v=T['v']; B.add(v@np.asarray(AX[ax]).T+t,T['q'],None,np.zeros((len(v),2)),wc=T['wc'],edge=T['edge'],end=T['end'],rnd=T['rnd'])
    for sx in (-1,1):                                                             # four carrying handles
        for y in (-.17,.17):
            P=spline([(sx*W/2,y-.055,Z),(sx*(W/2+.030),y-.050,Z-.004),(sx*(W/2+.042),y,Z-.006),(sx*(W/2+.030),y+.050,Z-.004),(sx*W/2,y+.055,Z)],40); v,q,t,uv=tube(P,.0085,14); withuv(B,v,q,t,np.zeros_like(uv),70+sx,1)
    legs=[(-.255,-.30,-2.2),(.255,-.30,-.94),(0,.30,np.pi/2)]
    def flat(P,w,th,M,T,seed,uvk=1.,**k):
        o=ribbon(P,w); v,t=plate(o,th,**k); uv=np.stack([v[:,2]*2.0+seed*.125,v[:,0]*0+.5+v[:,0]*0],-1); L=np.linalg.norm(v[:,None,[0,2]]-np.asarray(P)[None],axis=-1); i=L.argmin(1); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.asarray(P),axis=0),axis=1))]; Pn=np.asarray(P); TT=np.gradient(Pn,axis=0); TT/=np.linalg.norm(TT,axis=1)[:,None]; d=(v[:,[0,2]]-Pn[i]); ww=np.broadcast_to(w,(len(Pn),))[i]; uv=np.stack([(s[i]+(d*TT[i]).sum(1))/ww/8*uvk+seed*.125,(d[:,1]*TT[i,0]-d[:,0]*TT[i,1])/ww+.5],-1); withuv(B,v@M.T+T,None,t,uv,seed,2)
    for i,(x,y,a) in enumerate(legs):
        M=rotm(0,0,a); T=np.array([x,y,0.])
        n=90; P=spline([(-.012,Z-.03),(.018,Z-.10),(.045,Z-.18),(.030,Z-.30),(-.008,Z-.43),(-.006,.075),(.018,.035),(.040,.022)],n); s=np.linspace(0,1,n); w=np.interp(s,[0,.15,.3,.75,.9,1],[.046,.052,.056,.034,.034,.036]); d=np.interp(s,[0,.3,.75,.9,1],[.040,.046,.030,.034,.030])       # curved leg
        Q=np.stack([P[:,0],P[:,0]*0,P[:,1]],-1); sec=np.stack([circ(1,28,a_/2,b_/2,5) for a_,b_ in zip(w,d)]); v,q,t,uv=sweep(Q,sec,up=(1,0,0)); lv=np.r_[np.tile(sec[0],(1,1)).repeat(1,0)][:, :]; side=np.concatenate([sc for sc in sec]); u2=np.stack([uv[:n*28,0]/.05/8+i*.25,np.clip(side[:,0]/np.repeat(w,28)+.5,0,1)],-1); u2=np.r_[u2,u2[:1],u2[-1:]]; withuv(B,v@M.T+T,q,t,u2,20+i,2)
        for y1 in np.linspace(-.0135,.0135,4):                                    # paw: four toes, claws and a scroll at the heel
            for (c,sz) in (((.046,y1*1.15,.016),(.024,.0066,.0150)),((.066,y1*1.35,.010),(.010,.0050,.0095)),((.076,y1*1.42,.0055),(.007,.0022,.0045))): v,q=ball((0,0,0),1,14,16); v=(v*sz+c)*[1.2,1.35,1.25]; withuv(B,v@M.T+T,q,None,np.zeros((len(v),2)),30+i,0)
        v,q=ball((0,0,0),1,14,18); v=v*[.026,.020,.017]+[.026,0,.019]; withuv(B,v@M.T+T,q,None,np.zeros((len(v),2)),33+i,0)
        for a2 in np.linspace(0,1,1): 
            th=np.linspace(0,3.6*np.pi,60); r=.021*(1-th/th[-1]*.62); P=np.stack([-.018-r*np.cos(th),.030+r*np.sin(th)],-1); flat(P,.0070,.024,M,T,34+i,bev=.0006)
        for sg,(tx,ty) in zip((-1,1),(((-.372,-.386),(-.050,-.388)),((.050,-.388),(.372,-.386)),((-.345,.388),(.345,.388)))[i]):   # struts sweeping up from the foot to the frame
            dx_,dy_=tx-x,ty-y; L=math.hypot(dx_,dy_); M2=rotm(0,0,math.atan2(dy_,dx_)); k=L/.235; q=lambda *p:[(u*k,z) for u,z in p]
            P=spline(q((.004/k,.050),(.075,.115),(.118,.20),(.105,.30),(.135,.40),(.205,.485),(.235,Z-.031)),70); w=np.interp(np.linspace(0,1,70),[0,.4,.6,1],[.020,.028,.025,.032]); flat(P,w,.018,M2,T,50+i*2+(sg>0))
            c0=.118*k; P=spline([(c0-.006,.235),(c0-.040,.275),(c0-.066,.258),(c0-.056,.226),(c0-.036,.236)],40); flat(P,.0125,.016,M2,T,56+i,bev=.0007)
            c0=.150*k; P=spline([(c0,.425),(c0+.040,.402),(c0+.062,.428),(c0+.046,.456),(c0+.028,.442)],40); flat(P,.0125,.016,M2,T,58+i,bev=.0007)
    def tree(cx,M,T,seed,ht=.145,k=1.):                                             # stepped little 'tree' bracket under the frame
        o=[]; st=[(.012,0),(.012,.026),(.040,.026),(.040,.040),(.018,.052),(.018,.066),(.058,.066),(.058,.080),(.028,.094),(.028,.104),(.078,.104),(.078,.120),(.044,.132),(.044,ht)]; r=np.array(st)*[k,1]; o=np.r_[r,(r*[-1,1])[::-1]]; o=o+[cx,Z-.031-ht]; hh=[]
        for (u,z,ru) in ((0,.128,.012),): b=np.linspace(0,2*np.pi,20,endpoint=False); hh.append(np.stack([cx+ru*np.cos(b),Z-.031-ht+z-.012+ru*.8*np.sin(b)],-1))
        v,t=plate(o,.017,holes=hh); withuv(B,v@M.T+T,None,t,np.stack([(v[:,0]-cx)/.16/8+seed*.125+.0625,(v[:,2]-(Z-.031-ht))/.16+.02],-1),seed,2)
    for j,cx in enumerate((-.09,.09)): tree(cx,np.eye(3),np.array([0,-(D/2-.013),0]),80+j)
    for j,cx in enumerate((-.24,.24)): tree(cx,np.eye(3),np.array([0,(D/2-.013),0]),82+j)
    for sx in (-1,1):
        for j,cx in enumerate((-.10,.12)): tree(cx,rotm(0,0,np.pi/2),np.array([sx*(W/2-.013),0,0]),84+j+sx)
    return A.make(name+'_top',top),B.make(name+'_frame',box)
def plaintable(mat,name='table',seed=0,w=.62,d=.52,h=.46):
    S=Soup(); n=44; na=120; r=np.linspace(0,1,n); a=np.linspace(0,2*np.pi,na,endpoint=False); O=circ(1,na,w/2,d/2,4.5); rr=r[:,None,None]; top=np.concatenate([O[None]*rr,np.broadcast_to(.022*ss(r,.80,.93)[:,None,None]-.006*ss(r,.965,1)[:,None,None],(n,na,1))],-1); bot=top[::-1].copy(); bot[...,2]=-.012+.014*ss(r[::-1],.72,.95)[:,None]; bot[...,:2]*=.985; v=np.concatenate([top.reshape(-1,3),bot.reshape(-1,3)]); v[:,2]+=.002*fbm(v*[8,8,0]+seed,2)+h
    g=np.random.default_rng(seed); wc=lambda v,o: np.stack([v[:,0]+o,v[:,1]+.05,v[:,2]-h-.11],-1); S.add(v,np.r_[grid(2*n,na,True,True)],None,wc=wc(v,seed*3.),edge=0.,end=0.,rnd=g.random())
    for (x,y,a) in ((-w*.34,-d*.28,-2.5),(w*.34,-d*.28,-.65),(0,d*.33,np.pi/2)):
        P=spline([(0,h-.004),(.030,h-.06),(.050,h-.15),(.022,h-.29),(-.004,.06),(.022,.018),(.055,.012)],50); M=rotm(0,0,a); Q=np.stack([P[:,0],0*P[:,0],P[:,1]],-1); k=np.interp(np.linspace(0,1,50),[0,.12,.4,.85,1],[1.7,1.15,1.,.72,.85]); v,q,t,_=sweep(Q,circ(1,18,.017,.015,3)[None]*k[:,None,None],up=(1,0,0)); v=v@M.T+[x,y,0]; S.add(v,q,t,wc=np.stack([v[:,2]+seed,v[:,0]+.03-x,v[:,1]+.05-y],-1),edge=0.,end=0.,rnd=g.random())
    return S.make(name,mat)
def servingstand(mat,name='stand'):
    """inlaid upright face on two curved legs, rosette in the middle"""
    B=Soup(); W,H=.80,.95; x=np.linspace(-1,1,60); 
    out=np.r_[[(-W/2,.30),(-W/2,H)],[(W/2,H),(W/2,.30)],spline([(W/2,.30),(.30,.26),(.16,.30),(0,.34),(-.16,.30),(-.30,.26),(-W/2,.30)],60)[1:-1]]; hs=[]
    for cx in (-.27,.27):
        for cz in (.42,.60,.78): 
            for s in (-1,1): b=np.linspace(-np.pi/2,np.pi/2,16)*s; b=np.linspace(0,np.pi,16); hs.append(np.stack([cx+.052*np.cos(b)*1,cz+s*.012+s*.040*np.sin(b)],-1))
    v,t=plate(out,.020,holes=hs); withuv(B,v,None,t,np.stack([(v[:,0]+W/2)/.95,(v[:,2]*6.6)%1],-1),90,2)
    b=np.linspace(0,2*np.pi,80,endpoint=False); v,t=plate(np.stack([.165*np.cos(b),.60+.165*np.sin(b)],-1),.036); withuv(B,v,None,t,np.stack([.875+.125*(v[:,0]/.36+.5),(v[:,2]-.60)/.36+.5],-1),91,2)
    for s in (-1,1): P=spline([(s*.12,.44),(s*.20,.30),(s*.22,.16),(s*.15,.06),(s*.21,.012)],60); v,q,t,uv=sweep(np.stack([P[:,0],0*P[:,0]-.016,P[:,1]],-1),circ(1,20,.018,.013,4),up=(0,1,0)); withuv(B,v,q,t,np.stack([uv[:,0]/.035/8,uv[:,1]],-1),92+s,2)
    v=plank(W,.24,.018,95,); addT_=v; B.add(v['v']+[0,.11,H],v['q'],None,np.zeros((len(v['v']),2)),wc=v['wc'],edge=v['edge'],end=v['end'],rnd=v['rnd']); return B.make(name,mat)
# ---------- lights with a body
def lantern(tin,glass,flame,name='lantern'):
    S=Soup(); v,q,_=lathe(shell(spline([(0,0),(.070,0),(.076,.006),(.076,.040),(.062,.052),(.030,.058),(.026,.070)],50),.001),72); S.add(v,q)
    v,q,_=lathe(spline([(.030,.070),(.040,.074),(.040,.080),(.024,.086),(.024,.090)],20),48); S.add(v,q); v,q,_=lathe([(.034,.205),(.046,.206),(.047,.214),(.040,.222),(.036,.245),(.026,.262),(.030,.268),(.018,.285),(.0,.288)],64); S.add(v,q)
    for s in (-1,1): P=spline([(s*.070,0,.020),(s*.090,0,.07),(s*.088,0,.16),(s*.074,0,.235),(s*.036,0,.246)],50); S.add(*tube(P,.0068,12)[:3])
    for z in (.105,.185): v,q=ring(.051,.0016,60,6,(0,0,z)); S.add(v,q)
    for k in range(4): a=k*np.pi/2+.4; S.add(*tube([(.050*math.cos(a),.050*math.sin(a),.085),(.050*math.cos(a),.050*math.sin(a),.21)],.0013,6)[:3])
    P=spline([(-.082,0,.20),(-.090,.03,.28),(-.05,.06,.355),(0,.068,.372),(.05,.06,.355),(.090,.03,.28),(.082,0,.20)],60); S.add(*tube(P,.0018,8)[:3])
    b=S.make(name,tin); pr=spline([(.030,.088),(.044,.115),(.049,.145),(.044,.175),(.034,.206)],40); v,q,_=lathe(np.r_[pr,(pr-[.0016,0])[::-1]],72); g=mesh(name+'_glass',v,q,mat=glass); v,q,_=lathe(spline([(0,.094),(.0075,.100),(.0105,.112),(.0070,.128),(.0025,.142),(0,.150)],24),20); f=mesh(name+'_flame',v,q,mat=flame); return b,g,f
def oillamp(clay,flame,name='oillamp'):
    S=Soup(); v,q,_=lathe(shell(spline([(0,0),(.034,.001),(.050,.014),(.052,.028),(.044,.036)],36),.004),64); v=v.copy(); a=np.arctan2(v[:,1],v[:,0]); k=np.exp(-(a/.33)**2)*ss(v[:,2],.006,.03); v[:,0]+=k*.036; v[:,1]*=1-.45*k; v[:,2]+=k*.006; S.add(v,q); b=S.make(name,clay)
    v,q,_=lathe(spline([(0,0),(.0050,.006),(.0068,.014),(.0045,.026),(.0018,.036),(0,.043)],20),16); v=v+np.stack([.004*np.sin(v[:,2]*70)*v[:,2]/.04,0*v[:,2],0*v[:,2]],-1); f=mesh(name+'_flame',v+[.074,0,.038],q,mat=flame); return b,f
def pebble(name,mat,seed,r=.042,n=26):
    v,q=ball((0,0,0),1,n,n*2); g=np.random.default_rng(seed); s=np.array([1,g.uniform(.78,.98),g.uniform(.58,.82)]); N=g.normal(size=(9,3)); N/=np.linalg.norm(N,axis=1)[:,None]; cut=g.uniform(.66,.98,9); k_=(v@N.T)/cut; rad=1/np.maximum((np.maximum(k_,0)**14).sum(1)**(1/14.),.86); v=v*(rad*(1+.09*perlin(v*1.3+seed*7)+.05*perlin(v*3+seed)+.022*perlin(v*8+seed)+.010*perlin(v*17+seed)))[:,None]*s*r; return mesh(name,v,q,mat=mat)
# ---------- things for the feast
def rugimg(W=1024,H=1536,seed=2):
    from PIL import Image,ImageDraw
    c=dict(r=(120,28,20),o=(196,132,42),b=(28,38,66),w=(214,190,146),k=(48,22,18)); im=Image.new('RGB',(W,H),c['r']); d=ImageDraw.Draw(im); u=W//32
    for k,(i,f) in enumerate(((0,'b'),(1.0,'w'),(1.4,'k'),(4.6,'w'),(5.0,'o'))): d.rectangle([i*u,i*u,W-i*u,H-i*u],fill=c[f])
    d.rectangle([5.6*u,5.6*u,W-5.6*u,H-5.6*u],fill=c['r'])
    def dia(x,y,s,cols):
        for j,f in enumerate(cols): r=s*(1-j/len(cols)); n=6; pts_=[]; 
        for j,f in enumerate(cols):
            r=s*(1-j/len(cols)); st=u*.4
            for t in np.arange(-r,r,st): w=r-abs(t); d.rectangle([x-w,y+t,x+w,y+t+st],fill=c[f])
    for y in np.arange(9.5*u,H-6*u,7.25*u):
        for x in (W*.5-6*u,W*.5+6*u): dia(x,y,4.4*u,'obwkro')
        dia(W*.5,y+3.6*u,1.7*u,'wbo'); 
    for t in np.arange(3*u,W-3*u,2.6*u):
        for y in (3*u,H-3*u): dia(t+1.3*u,y,1.25*u,'wro')
    for t in np.arange(3*u,H-3*u,2.6*u):
        for x in (3*u,W-3*u): dia(x,t+1.3*u,1.25*u,'wro')
    a=np.asarray(im,np.float32)[::-1]/255; a=np.concatenate([a,np.ones((H,W,1),np.float32)],-1); b=bpy.data.images.new('rug',W,H); b.pixels.foreach_set(a.ravel()); b.pack(); return b
def rug(w=1.7,h=2.55):
    n=mat('rug'); uv=n.n('UVMap'); u=n.n('TexImage',{'Vector':n.vm('ADD',uv,n.vm('SCALE',n.vm('SUBTRACT',n.noise(uv,30,2,out='Color'),(.5,.5,.5)),Scale=.006))},image=rugimg()); c=n.mix(n.map(n.noise(n.scl(uv,6,90,1),1,4),.3,.7,0,.45),u,(.05,.025,.02)); weave=n.mul(n.m2('SINE',n.mul(n.sep(uv)[0],1500.)),n.m2('SINE',n.mul(n.sep(uv)[1],2200.))); n.end(n.pbr(c,.9,n.bump(n.add(n.mul(weave,.0009),n.mul(n.noise(uv,240,3),.0016)),1.),Specular_IOR_Level=.1,Sheen_Weight=.4))
    x=np.linspace(-w/2,w/2,170); y=np.linspace(-h/2,h/2,255); X,Y=np.meshgrid(x,y,indexing='ij'); p=np.stack([X,Y,0*X],-1); e=np.minimum(w/2-abs(X),h/2-abs(Y)); z=.007+.007*np.clip(fbm(p*[2.2,1.1,1],3),-.2,2)+.012*np.exp(-e/.05)*np.clip(perlin(p*2.7+4),0,1); X=X+.012*perlin(p*2+9); uv_=np.stack([X/w+.5,Y/h+.5],-1); S=Soup(); S.add(np.stack([X,Y,z],-1).reshape(-1,3),grid(170,255,False,True),None,uv_.reshape(-1,2))
    g=np.random.default_rng(1)
    for s in (-1,1):
        for xx in np.linspace(-w/2,w/2,150): L=g.uniform(.05,.085); P=np.array([[xx,s*h/2,.006],[xx+g.normal()*.004,s*(h/2+L*.5),.004],[xx+g.normal()*.010,s*(h/2+L),.003]]); v,q,t,_=tube(P,[.003,.003,.0018],5); S.add(v,q,t,np.full((len(v),2),[.5,.012]))
    return S.make('rug',n.m)
def breadmat():
    n=mat('bread'); p=n.n('TexCoord',out='Object'); a=n.noise(p,22,5,.6); b=n.noise(p,140,4,.6); return n.end(n.pbr(n.mix(n.map(a,.38,.66),(.62,.38,.16),n.mix(n.map(b,.4,.6),(.27,.115,.035),(.45,.22,.07))),.8,n.bump(n.add(n.mul(a,.006),n.mul(b,.0015)),1.)))
def bread(m,seed,r=.10):
    v,q=ball((0,0,0),1,24,48); v=v*[r,r*.93,.017]; v[:,2]+=.004*fbm(v*[30,30,0]+seed*3,3)*np.sign(v[:,2]+1e-6)*(v[:,2]>0); v[:,:2]*=(1+.05*perlin(v*[9,9,0]+seed))[:,None]; return mesh('bread%d'%seed,v,q,mat=m)

# ---------- pass 2: things in bowls, brooch, bag, low table
def inbowl(mat,seed=0,level=.0060,rad=.058,amp=.0022,name='sediment',n=70,m=180,crack=0.,climb=0.):
    """fine silt or dried food lying in the bottom of a petalled bowl; the bowl itself cuts its edge"""
    r=np.linspace(0,1,n)*rad; a=np.linspace(0,2*np.pi,m,endpoint=False); rr,aa=np.meshgrid(r,a,indexing='ij'); p=np.stack([rr*np.cos(aa),rr*np.sin(aa),0*rr+seed],-1); z=level+amp*fbm(p*[55,55,1],3)+amp*.35*fbm(p*[260,260,1]+9,2)+climb*(rr/rad)**4*(1+.8*perlin(p*[40,40,1]+3))
    z-=.004*ss(rr/rad,.86,1.)*(climb==0); p[...,2]=z; return mesh(name,p.reshape(-1,3),grid(n,m,True,True),mat=mat)
def lathetable(mat,w,d,h,seed,name='lowtable',th=.030,n=3):
    """low pine table: thick hewn boards on two cross bearers and four stub legs"""
    S=Soup(); g=np.random.default_rng(seed); y=-d/2
    for i in range(n): b=d/n*(1+.0); T=timber(w+g.normal()*.006,b-.004,th,dx=.010,ds=.005,r=.0035,wob=.0016,adze=.0009,seed=seed+i,ends=8); addT(S,T,None,(g.normal()*.004,y+b/2,h-th/2+g.normal()*.0008)); y+=b
    for s in (-1,1): T=timber(d-.03,.055,.045,dx=.014,ds=.008,r=.004,seed=seed+10+s); addT(S,T,AX['y'],(s*(w/2-.10),0,h-th-.0225))
    for s in (-1,1):
        for q in (-1,1): T=timber(h-th-.045,.050,.050,dx=.014,ds=.008,r=.006,seed=seed+20+s+3*q); addT(S,T,AX['z'],(s*(w/2-.10),q*(d/2-.06),(h-th-.045)/2))
    return S.make(name,mat)
def brooch(mat,name='brooch',k=1.,R=.021,studs=3,seed=0,fine=1.):
    """arched Phrygian safety pin: heavy half-round bow with moulded blocks, two-turn spring, pin, catch. Stands in xz, about 5 x 3.4 cm"""
    S=Soup(); g=np.random.default_rng(seed); f=lambda n:max(6,int(n*fine)); a=np.linspace(np.pi,0,f(80)); P=np.stack([R*np.cos(a),0*a,R*np.sin(a)*1.04+.004],-1); t=np.linspace(0,1,len(a)); w=.0042+.0010*np.sin(np.pi*t); S.add(*sweep(P,np.stack([circ(1,f(28),x,x*.80,2.7) for x in w]),up=(0,1,0))[:3])
    def block(ang,sc,n=3):                                                          # moulded block: thin discs between fat ones, across the bow
        c=np.array([R*np.cos(ang),0,R*np.sin(ang)*1.04+.004]); T=np.array([np.sin(ang),0,-np.cos(ang)]); X=np.linspace(-.0044,.0044,f(60)); u=X/.0044; pr=.0056+.0017*np.clip(np.cos(u*n*np.pi*.98),-.35,1)-.0010*abs(u)**6; Q=c+X[:,None]*T*sc; S.add(*sweep(Q,np.stack([circ(1,f(36),x*sc,x*sc*.90,3.2) for x in pr]),up=(0,1,0))[:3])
        for s in (-1,1): v,q=ball((0,0,0),.0022*sc,f(12),f(16)); S.add(v+c+[0,s*.0062*sc,0],q)
    for ang in ((np.pi*.985,1.05),(np.pi*.5,1.0),(np.pi*.015,1.05)) if studs==3 else ((np.pi*.985,1.0),(np.pi*.72,.8),(np.pi*.5,1.),(np.pi*.28,.8),(np.pi*.015,1.)): block(*ang)
    th=np.linspace(0,2*np.pi*2.25,f(110)); r=.0043; C=np.array([-R-.0002,0,-.0060]); H=np.stack([C[0]+r*np.sin(th),-.0032+.0062*th/th[-1],C[2]+r*np.cos(th)],-1); st=np.array([[-R,-.0032,.0030]]); e=H[-1]; T=H[-1]-H[-2]; T/=np.linalg.norm(T)
    L=np.linspace(0,1,f(50))[:,None]; tip=np.array([R+.0035,.0002,-.0046]); pin=e*(1-L)+tip*L+np.array([0,0,-1])*.0016*np.sin(L*np.pi); Q=np.r_[st,H,pin[2:]]; S.add(*tube(Q,np.r_[np.full(len(H)+1,.00105),np.linspace(.00105,.00025,len(pin)-2)],f(12))[:3])
    v=np.array([[R-.004,-.0016,.004],[R+.004,-.0016,.004],[R+.0045,-.0016,-.0060],[R-.002,-.0016,-.0060],[R-.002,.0016,-.0072],[R+.0045,.0016,-.0072],[R+.0045,.0024,-.0045],[R-.002,.0024,-.0045]]); hk=spline([(-.0004,.004),(-.0010,-.002),(-.0014,-.0056),(.0004,-.0072),(.0022,-.0058),(.0020,-.0036)],f(30)); n=len(hk); X=np.linspace(-.0045,.0045,6)+R; vv=np.array([[x+.0006*np.sin(i),y,z] for i,(y,z) in enumerate(hk) for x in X]); S.add(np.r_[vv,vv+[0,.0008,0]],np.r_[grid(n,6),grid(n,6,False,True,n*6)])
    me=S.make(name,mat); 
    if k!=1: v=pts(me,None)*k; me.vertices.foreach_set('co',v.astype(np.float32).ravel()); me.update()
    return me
