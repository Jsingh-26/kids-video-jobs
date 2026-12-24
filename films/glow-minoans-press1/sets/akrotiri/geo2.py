"""Round 2 geometry: hewn logs that sit in the plaster, twisted rope, reeds, broom, awning, lattice, bed frame, pumice drape, grain."""
import bpy, math, numpy as np, geo as g
from geo import fbm,tube,join,grid_faces,rotz,rot,rrot
def warp(V,seed,top=6.,amp=1.):
    """slow slump of a whole house front, shared by the wall and everything set in it; V local (front y=0)"""
    p=np.c_[V[:,0]*.32,V[:,0]*0+seed*3.1,V[:,2]*.32]; dy=.085*amp*fbm(p,1.,2,seed+61); dz=.10*amp*fbm(np.c_[V[:,0]*.45,V[:,0]*0+seed,V[:,2]*.12],1.,2,seed+62)*np.clip(V[:,2]/2.5,0,1); dx=.06*amp*fbm(np.c_[V[:,2]*.5,V[:,0]*.18,V[:,0]*0+seed],1.,2,seed+63)*np.clip(V[:,2]/2.,0,1)
    k=np.clip(1-V[:,1]/1.2,0,1); return V+np.stack([dx,dy*k,dz],1)
def log(p0,p1,d,seed,hewn=0.,taper=.1,n=8,flat=1.,knots=1):
    """a pole: round, tapering, knots, a slow bend. hewn 0..1 squares it with an adze. d diameter, flat = height/width"""
    p0,p1=np.array(p0,float),np.array(p1,float); L=np.linalg.norm(p1-p0); r=np.random.default_rng(seed); m=max(7,int(L/.03)); t=np.linspace(0,1,m); a=np.linspace(0,2*np.pi,4*n,endpoint=False); c,s=np.cos(a),np.sin(a); ex=1-.42*hewn
    pr=np.stack([np.sign(c)*np.abs(c)**ex,np.sign(s)*np.abs(s)**ex*flat],1)*d/2; ov=1+.09*np.cos(2*a+r.uniform(0,6))+.05*np.cos(3*a+r.uniform(0,6)); pr=pr*ov[:,None]
    P=np.zeros((m,4*n,3)); P[...,0]=(t*L)[:,None]; P[...,1:]=pr[None]*(1-taper*t[:,None,None]); e=np.array([1,.86,.86]);z=np.array([1,.03,.03])
    bu=np.array([d*.05,0,0]); P=np.concatenate([P[:1]*z-bu,P[:1]*e-bu,P,P[-1:]*e+bu,P[-1:]*z+bu]); m+=4; V=P.reshape(-1,3); nn=V*[0,1,1]; nn=nn/np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-6); q=V*[.35,1,1]+seed*5.1
    h=.05*d*fbm(q,7,3,seed)-.05*d*np.clip(fbm(q*[.4,1,1],30,2,seed+7)-.2,0,1)*2
    if hewn>0: h=h-.05*d*hewn*np.abs(np.sin(V[:,0]*(16+5*r.random())+2*fbm(q,3,2,seed+4)+r.uniform(0,6)))
    for _ in range(r.integers(1,4)*knots): u,w=r.uniform(0,L),r.uniform(0,6.28); da=np.angle(np.exp(1j*(np.tile(a,m)-w))); h=h+.10*d*np.exp(-((V[:,0]-u)/(.4*d))**2-(da/.45)**2)
    V2=V+nn*h[:,None]; b=.022*min(L,2.5); V2[:,1]+=b*fbm(np.c_[V[:,0]*.6,V[:,0]*0,V[:,0]*0]+seed,1.,2,seed+1); V2[:,2]+=b*.7*fbm(np.c_[V[:,0]*.6,V[:,0]*0,V[:,0]*0]+seed,1.,2,seed+2)
    X=(p1-p0)/L; Z=np.array([0,0,1.]) if abs(X[2])<.9 else np.array([0,1.,0]); Y=np.cross(Z,X);Y/=np.linalg.norm(Y);Z=np.cross(X,Y); end=np.zeros((m,4*n)); end[:2]=1;end[-2:]=1
    return V2@np.stack([X,Y,Z])+p0,grid_faces(m,4*n,wv=True)[:,::-1],{'tc':np.c_[V[:,0]+seed*1.3%29,np.tile(a,m)*d*.55+seed*.7%13,V[:,2]*0+seed%7].astype(np.float32),'rnd':np.full(len(V),(seed*.6180339)%1,np.float32),'endg':end.ravel().astype(np.float32)}
def rope(P,r,seed=0,pitch=None,fuzz=0,closed=False,strands=3,seg=6):
    """three real strands laid round each other, plus loose fibres. P control points"""
    from scipy.interpolate import CubicSpline as CS
    P=np.array(P,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; L=s[-1]; pitch=pitch or r*7.; n=int(L/(pitch/9)); C=CS(s,P,bc_type='periodic' if closed else 'not-a-knot')(np.linspace(0,L,n)); T=np.gradient(C,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)
    ref=np.array([.0123,1.,.021]); 
    if abs(T@ref).mean()>.75: ref=np.array([1.,.02,.013])
    B=np.cross(T,ref);B/=np.linalg.norm(B,axis=1,keepdims=True);N=np.cross(B,T); ph=np.linspace(0,L/pitch*2*np.pi,n); rg=np.random.default_rng(seed); out=[]; a=np.linspace(0,2*np.pi,seg,endpoint=False); rs=r*.56
    for k in range(strands):
        p=ph+k*2*np.pi/strands; c=C+r*.50*(B*np.cos(p)[:,None]+N*np.sin(p)[:,None])*(1+.12*fbm(np.c_[ph*.3,ph*0+k,ph*0],1.,2,seed+k))[:,None]
        V=(c[:,None]+rs*(B[:,None]*np.cos(a)[:,None]+N[:,None]*np.sin(a)[:,None])*(1+.16*rg.normal(size=(n,seg,1)))).reshape(-1,3); out.append((V,grid_faces(n,seg,wv=True),{'tc':np.c_[np.repeat(np.linspace(0,L,n),seg)*8,np.tile(a,n)*rs,np.full(n*seg,seed+k*3.)].astype(np.float32),'rnd':np.full(n*seg,.35+.3*rg.random(),np.float32),'edge':np.repeat(np.cos(p-ph+k),seg).astype(np.float32)*.0}))
    if fuzz:
        i=rg.integers(0,n,fuzz); th=rg.uniform(0,6.28,fuzz); d=B[i]*np.cos(th)[:,None]+N[i]*np.sin(th)[:,None]; l=rg.gamma(3,r*.35,fuzz)[:,None]; p0=C[i]+d*r*.8; p2=p0+(d*.75+T[i]*rg.normal(0,.9,(fuzz,1))+[0,0,-.25])*l; w=T[i]*r*.045; V=np.stack([p0-w,p0+w,p2],1).reshape(-1,3); F=np.arange(3*fuzz).reshape(-1,3); out.append((V,F,{'tc':V.astype(np.float32)}))
    return join(out)
def sticks(P0,P1,r,seed=0,k=5,bend=.03):
    """many thin stems at once (reeds, broom, straw). P0,P1 (n,3)"""
    n=len(P0); rg=np.random.default_rng(seed); t=np.linspace(0,1,6); a=np.linspace(0,2*np.pi,k,endpoint=False); d=P1-P0; L=np.linalg.norm(d,axis=1); X=d/L[:,None]; ref=np.where(np.abs(X[:,2:3])>.9,[[0,1.,0]],[[0,0,1.]]); Y=np.cross(ref,X);Y/=np.linalg.norm(Y,axis=1,keepdims=True);Z=np.cross(X,Y); bv=(Y*rg.normal(0,1,(n,1))+Z*rg.normal(0,1,(n,1)))*L[:,None]*bend; r=np.broadcast_to(r,(n,))
    C=P0[:,None]+d[:,None]*t[None,:,None]+bv[:,None]*(np.sin(np.pi*t))[None,:,None]; rr=r[:,None]*(1-.35*t)[None]; V=C[:,:,None]+rr[:,:,None,None]*(Y[:,None,None]*np.cos(a)[None,None,:,None]+Z[:,None,None]*np.sin(a)[None,None,:,None]); F=(grid_faces(6,k,wv=True)[None]+(np.arange(n)*6*k)[:,None,None]).reshape(-1,4); V=V.reshape(-1,3)
    return V,F,{'tc':np.c_[np.tile(np.repeat(t,k),n)*np.repeat(L,6*k),np.repeat(rg.random(n),6*k)*9,np.repeat(rg.random(n),6*k)*5].astype(np.float32),'rnd':np.repeat(rg.random(n),6*k).astype(np.float32),'edge':np.zeros(len(V),np.float32)}
def bundle(h=1.9,r=.11,n=150,seed=0,spread=2.1):
    """drying reeds tied twice, stood upright; foot at origin"""
    rg=np.random.default_rng(seed); t=rg.uniform(0,6.28,n); q=np.sqrt(rg.random(n))*r; b=np.c_[q*np.cos(t),q*np.sin(t),rg.uniform(0,.05,n)]; e=np.c_[b[:,0]*spread+rg.normal(0,.05,n),b[:,1]*spread+rg.normal(0,.05,n),h*rg.uniform(.72,1.05,n)]; P=[sticks(b,e,rg.uniform(.003,.0065,n),seed)]
    for z in(.32*h,.62*h): rr=r*(1+(spread-1)*z/h)*1.0; c=np.linspace(0,2*np.pi,13); P+=[rope(np.c_[rr*np.cos(c),rr*np.sin(c),z+.012*k+.01*np.sin(c)],.006,seed+k,closed=False) for k in range(3)]
    return join(P)
def broom(h=1.25,seed=0):
    rg=np.random.default_rng(seed); n=170; t=rg.uniform(0,6.28,n); q=np.sqrt(rg.random(n)); a=np.c_[q*.022*np.cos(t),q*.022*np.sin(t),np.full(n,.46)+rg.uniform(0,.06,n)]; b=np.c_[q*.12*np.cos(t)+.02,q*.05*np.sin(t),rg.uniform(0,.05,n)]; P=[sticks(a,b,.0017,seed,4,.05),log((0,0,.42),(.01,.0,h),.026,seed+1)]; c=np.linspace(0,2*np.pi,13); P+=[rope(np.c_[.026*np.cos(c),.026*np.sin(c),.44+.011*k+c*0],.005,k) for k in range(5)]; return join(P)
def reedmat(w,l,seed=0,sag=.12,r=.006,gap=.0145,z=lambda x,y:0*x):
    """mat of reeds laid along X, tied by cords along Y; rough ends"""
    rg=np.random.default_rng(seed); n=int(l/gap); y=np.arange(n)*gap+rg.normal(0,.0015,n); P0=np.c_[rg.uniform(-.06,.03,n),y,z(0*y,y)+rg.normal(0,.0025,n)]; Pm=np.c_[np.full(n,w/2),y,z(0*y+w/2,y)-sag*(.8+.3*np.sin(y*3+seed))+rg.normal(0,.0025,n)]; P1=np.c_[w+rg.uniform(-.03,.09,n),y,z(0*y+w,y)+rg.normal(0,.0025,n)]
    t=np.linspace(0,1,9); a=np.linspace(0,2*np.pi,5,endpoint=False); C=np.stack([P0*(1-u)**2+2*u*(1-u)*(2*Pm-.5*P0-.5*P1)+P1*u*u for u in t],1); rr=rg.uniform(.8,1.25,n)*r; V=C[:,:,None]+rr[:,None,None,None]*(np.array([0,1.,0])*np.cos(a)[:,None]+np.array([0,0,1.])*np.sin(a)[:,None])[None,None]; F=(grid_faces(9,5,wv=True)[None]+(np.arange(n)*45)[:,None,None]).reshape(-1,4); V=V.reshape(-1,3); T=np.c_[np.tile(np.repeat(t,5),n)*w,np.repeat(rg.random(n),45)*9,np.repeat(rg.random(n),45)*5]; Q=[(V,F,{'tc':T.astype(np.float32),'rnd':np.repeat(rg.random(n),45).astype(np.float32)})]
    for u in(.08,.36,.64,.92): j=np.arange(0,n,3); c=(C[j,int(u*8)]); Q.append(tube(c+[0,0,r*1.2],.004,5,1,3))
    return join(Q)
def lattice(w,h,seed=0,n=(5,6)):
    """thin sticks tied in a grid, set inside an opening; local x 0..w, z 0..h"""
    rg=np.random.default_rng(seed); P=[]
    for i in range(n[0]): x=w*(i+1)/(n[0]+1)+rg.normal(0,.01); P.append(log((x,0,-.02),(x+rg.normal(0,.012),0,h+.02),.026,seed*31+i,n=4))
    for i in range(n[1]): z=h*(i+1)/(n[1]+1)+rg.normal(0,.01); P.append(log((-.02,.018,z),(w+.02,.018,z+rg.normal(0,.012)),.024,seed*31+20+i,n=4))
    return join(P)
def bed2(seed=1,L=1.75,W=.74,H=.36):
    """low cord-strung bed: four turned-out legs, round rails, a close diagonal net"""
    P=[];k=seed*31; r=np.random.default_rng(seed)
    for x in(.04,L-.04):
        for y in(.04,W-.04): P.append(log((x,y,0),(x+r.normal(0,.008),y+r.normal(0,.008),H+.12),.078,k:=k+1,.35,-.08))
    for y in(.04,W-.04): P.append(log((-.05,y,H),(L+.05,y,H+.012),.062,k:=k+1,.2))
    for x in(.04,L-.04): P.append(log((x,-.04,H+.01),(x,W+.04,H),.062,k:=k+1,.2))
    C=[]; n=12
    for sg in(1,-1):
        for i in range(-int(W/L*n)-1,n+1):
            x0=(i+.5)*L/n; x1=x0+W*.95; a=np.array([x0,.05]);b=np.array([x1,W-.05])
            if x0<.05: a=np.array([.05,.05+(.05-x0)/.95]) 
            if x1>L-.05: b=np.array([L-.05,.05+(L-.05-x0)/.95])
            if a[1]>=W-.06 or b[0]-a[0]<.12: continue
            if sg<0: a[1],b[1]=W-a[1],W-b[1]
            m=(a+b)/2; C.append(tube([(a[0],a[1],H+.03),(m[0],m[1],H-.035),(b[0],b[1],H+.03)],.0085,6,1,i+30*sg))
    return join(P),join(C)
def crinkle(V,seed,a=.01,f=4.): return V+a*np.stack([fbm(V+seed,f,3,seed+k) for k in range(3)],1)
def cloth(w,l,seed,res=.022,fold=.03):
    """hanging cloth, local x 0..w, z 0..-l, soft vertical folds that open toward the foot"""
    xs=np.arange(0,w+res,res); zs=np.arange(0,l+res,res); X,Z=np.meshgrid(xs,zs,indexing='ij'); q=np.c_[X.ravel(),Z.ravel()*0,Z.ravel()]; u=Z.ravel()/l; y=fold*(.35+u)*np.sin(X.ravel()/w*2*np.pi*(3.2+3.*(fold<.02))+(2.2+1.6*(fold<.02))*fbm(q,1.7,2,seed)+seed)+.03*u*fbm(q,2.,3,seed+4); dz=.03*fbm(np.c_[X.ravel(),X.ravel()*0,X.ravel()*0],3.,2,seed)*u; V=np.c_[X.ravel()+.02*fbm(q,2,2,seed+9)*u,y,-Z.ravel()+dz]; return V,grid_faces(len(xs),len(zs)),{'tc':np.c_[X.ravel(),y,Z.ravel()].astype(np.float32),'rnd':np.full(len(V),.5,np.float32)}
def folded(w=.42,l=.3,h=.11,seed=1,n=5):
    """folded cloth: a few soft layers"""
    P=[]
    for i in range(n): b=g.rbox((w+.012*math.sin(i*2.1+seed),l+.01*math.cos(i*1.7),h/n*1.25),h/n*.6,16,seed*9+i,.006,5.); P.append((b[0]+[.006*math.sin(i*3.),.004*math.cos(i*5.),h/n*(i+.5)],b[1],b[2]))
    return join(P)
# ---------------------------------------------------------------- pumice that has settled on whatever looks up
def drape(S,box,res,T,under=None,zmax=30.,seed=0,jump=.75,zmin=-3.):
    """ray-cast the finished scene from above; return a pillowy layer T metres thick that thins to nothing at every edge.
    under(q)->z : skip what lies below that height (the deep ground layer). Returns V,F"""
    from scipy.ndimage import distance_transform_edt as edt, gaussian_filter
    xs=np.arange(box[0],box[1],res);ys=np.arange(box[2],box[3],res); nx,ny=len(xs),len(ys); Z=np.full(nx*ny,-99.)
    for ob in S.objects:                                  # z-buffer of every plain mesh, by sampling its faces (instances are ignored)
        if ob.type!='MESH' or ob.hide_viewport or ob.modifiers or ob.name.startswith(('sea','pum','drape')): continue
        me=ob.data; V=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); Mw=np.array(ob.matrix_world); V=V@Mw[:3,:3].T+Mw[:3,3]
        if V[:,0].max()<box[0] or V[:,0].min()>box[1] or V[:,1].max()<box[2] or V[:,1].min()>box[3]: continue
        n=len(me.polygons); st=np.empty(n,np.int32); me.polygons.foreach_get('loop_start',st); ct=np.empty(n,np.int32); me.polygons.foreach_get('loop_total',ct); L=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',L)
        F=np.stack([L[st],L[st+1],L[st+2],L[np.where(ct>3,st+3,st+2)]],1); P=V[F]; m=(P[:,:,0].max(1)>box[0])&(P[:,:,0].min(1)<box[1])&(P[:,:,1].max(1)>box[2])&(P[:,:,1].min(1)<box[3]); P=P[m]; e=np.maximum(np.linalg.norm((P[:,1]-P[:,0])[:,:2],axis=1),np.maximum(np.linalg.norm((P[:,2]-P[:,1])[:,:2],axis=1),np.linalg.norm((P[:,3]-P[:,0])[:,:2],axis=1))); k=np.clip(np.ceil(e/res*1.5).astype(int)+1,1,400)
        for kk in np.unique(k):
            Q=P[k==kk]; t=(np.arange(kk)+.5)/kk
            for u in t:
                for v in t:
                    p=(Q[:,0]*(1-u)+Q[:,1]*u)*(1-v)+(Q[:,3]*(1-u)+Q[:,2]*u)*v; i=np.round((p[:,0]-box[0])/res).astype(int); j=np.round((p[:,1]-box[2])/res).astype(int); o=(i>=0)&(i<nx)&(j>=0)&(j<ny)&(p[:,2]<zmax); np.maximum.at(Z,i[o]*ny+j[o],p[o,2])
    Z=Z.reshape(nx,ny); Z[Z<-90]=np.nan
    X,Y=np.meshgrid(xs,ys,indexing='ij'); q=np.stack([X.ravel(),Y.ravel()],1); u=under(q).reshape(Z.shape) if under is not None else np.full(Z.shape,-1e9); ok=np.isfinite(Z)&(Z>u-.03)&(Z>zmin); Zf=np.where(np.isfinite(Z),Z,-99)
    st=np.zeros(Z.shape); 
    for a in(0,1):
        d=np.abs(np.diff(Zf,axis=a)); p0=np.pad(d,[(0,1),(0,0)] if a==0 else[(0,0),(0,1)]); p1=np.pad(d,[(1,0),(0,0)] if a==0 else[(0,0),(1,0)]); st=np.maximum(st,np.maximum(p0,p1))
    ok&=st<jump*res*1.9; dist=(edt(ok)-.4)*res; n1=fbm(np.c_[q,q[:,0]*0],2.2,3,seed).reshape(Z.shape); n2=fbm(np.c_[q,q[:,0]*0],14.,3,seed+4).reshape(Z.shape); th=np.minimum(T*(1+.45*n1),np.sqrt(np.maximum(dist-res,0)*T*1.25))-.02*(dist<res)+.006*n2*(dist>res); Zs=np.where(ok,Zf,0); w=gaussian_filter(ok.astype(float),1.); Zg=gaussian_filter(Zs,1.)/np.maximum(w,1e-6); zz=np.where(ok,.5*Zf+.5*Zg+th,Zf)
    k=ok.ravel(); V=np.c_[q,zz.ravel()]; F=grid_faces(len(xs),len(ys)); F=F[k[F].all(1)]; sp=np.ptp(V[F][:,:,2],axis=1); F=F[sp<res*2.2]; a=np.unique(F); m=-np.ones(len(V),np.int64); m[a]=np.arange(len(a)); return V[a],m[F]
