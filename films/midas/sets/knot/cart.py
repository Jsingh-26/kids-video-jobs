"""The farm cart: solid three-plank wheels fixed on a wooden axle, plank bed, natural curved pole, two-ox yoke with neck bows, peg."""
from util import *
KC=np.array([2.55,0.,1.02]); ZP,ZY,PX=.046,.046,.083; WR=.50; WY=.68
rg=np.random.default_rng(11)
def sup(n,e):
    t=np.linspace(0,2*np.pi,n,endpoint=False); c,s=np.cos(t),np.sin(t); return np.sign(c)*np.abs(c)**(2/e),np.sign(s)*np.abs(s)**(2/e)
def piece(name,P,side,a,b,mat,e=2.,seg=40,rough=.0012,low=.004,checks=0,pol=None,dirt=None,cap=True,off=0.,chk_w=.0016,bev=.004,ends=(.8,.8),straight=None,mod=None):
    """sweep a superellipse (half sizes a sideways, b in the third direction) along P. Grain runs along P"""
    P=np.asarray(P,float); n=len(P); a=np.broadcast_to(np.asarray(a,float),(n,)).copy(); b=np.broadcast_to(np.asarray(b,float),(n,)).copy(); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; S=np.broadcast_to(np.asarray(side,float),(n,3)); S=S-T*(S*T).sum(1)[:,None]; S=S/np.linalg.norm(S,axis=1)[:,None]; U=np.cross(T,S); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; off=np.broadcast_to(np.asarray(off,float),(n,))
    cx,cy=sup(seg,e); sd=rg.integers(1,900); ang=np.arctan2(cy,cx)
    X=off[:,None]+a[:,None]*cx; Y=b[:,None]*cy; G=np.stack([np.repeat(L,seg),X.ravel(),Y.ravel()],-1)
    q=G*np.array([2.2,9,9])+sd; d=low*fbm(q,3,.5,sd)+rough*fbm(G*np.array([9,110,110])+sd,3,.6,sd+5); ch=np.zeros(n*seg)
    for k in range(checks):
        s0=rg.uniform(.0,1)*L[-1]; ln=rg.uniform(.10,.45)*min(1.6,L[-1]); a0=rg.uniform(-np.pi,np.pi); w=rg.uniform(.5,1.4)*chk_w; s=np.repeat(L,seg); u=np.clip(1-((s-s0)/ln)**2,0,1); wa=a0+.10*pn(np.c_[s*7,np.full_like(s,k*7.7),np.full_like(s,sd)])+.03*pn(np.c_[s*40,np.full_like(s,k*3.7),np.full_like(s,sd)]); da=np.abs((np.tile(ang,n)-wa+np.pi)%(2*np.pi)-np.pi)*np.hypot(a.mean(),b.mean())*.75; ch=np.maximum(ch,(1-ss(da,w*u*.35,w*u*1.6+1e-6))*(u>0)*np.minimum(1,u*3))
    d=d-ch*.0075; nx=np.tile(cx,n)*np.repeat(b,seg); ny=np.tile(cy,n)*np.repeat(a,seg); l=np.hypot(nx,ny)+1e-9
    if e>3: nx,ny=np.tile(np.sign(cx)*np.abs(cx)**(e-1),n)*np.repeat(b,seg),np.tile(np.sign(cy)*np.abs(cy)**(e-1),n)*np.repeat(a,seg); l=np.hypot(nx,ny)+1e-9
    lim=np.minimum(1,np.repeat(np.minimum(a,b),seg)/.012); X=X.ravel()+nx/l*d*lim; Y=Y.ravel()+ny/l*d*lim
    V=np.repeat(P,seg,0)+X[:,None]*np.repeat(S,seg,0)+Y[:,None]*np.repeat(U,seg,0); F=gridfaces(n,seg,wrap=True,flip=True)
    if cap:
        for q,sgn in((0,-1),(n-1,1)):
            r0=q*seg+np.arange(seg); prev=r0; ctr=P[q]+S[q]*off[q]
            for sc,out in((1-.35*bev/max(.004,min(a[q],b[q])),.55*bev),(1-bev/max(.004,min(a[q],b[q])),.95*bev),(.72,bev),(.4,bev),(.02,bev)):
                sc=max(sc,.03); rel=V[r0]-ctr; nz=.0012*fbm(np.c_[G[r0,1:]*sc*150,np.full(seg,sc)]+sd,2) if sc<.9 else 0; nv=ctr+rel*sc+T[q]*sgn*(out+np.asarray(nz).reshape(-1,1) if sc<.9 else out); g=G[r0].copy(); g[:,1:]=(g[:,1:]-[off[q],0])*sc+[off[q],0]; m=len(V); V=np.r_[V,nv]; G=np.r_[G,g]; ch=np.r_[ch,ch[r0]*(sc>.55)]; j=np.arange(seg); j1=(j+1)%seg; f=np.stack([prev[j],prev[j1],m+j1,m+j],-1); F=np.r_[F,f if sgn>0 else f[:,::-1]]; prev=m+j
    pl=pol(V) if pol else np.zeros(len(V)); dr=dirt(V) if dirt else np.zeros(len(V)); G=G+np.array([0,rg.uniform(-.03,.03),rg.uniform(-.02,.02)])
    if straight is not None: q=V-np.asarray(straight[0]); G=np.stack([q@np.asarray(straight[1],float),q@np.asarray(straight[2],float),q@np.asarray(straight[3],float)],-1)      # sawn from a straight log: the grain runs out where the piece curves
    if mod: V,ch,pl=mod(V,ch,pl)
    return obj(name,V,F,mat,attrs={'g':G,'pol':np.clip(pl,0,1),'chk':ch,'dirt':dr,'rnd':np.full(len(V),rg.random())})
def line(p,q,n,bow=0.):
    t=np.linspace(0,1,n)[:,None]; p,q=np.array(p,float),np.array(q,float); r=p+(q-p)*t; r[:,2]+=bow*np.sin(np.pi*t[:,0]); return r
def poleaxis(x):
    return .595+(KC[2]-ZP-.595)*ss(x,.35,2.25)**.9
def pegmesh(M,loc=(0,0,0),R=None,n=520,seg=300):
    """the peg (hestor): a plain tapered pin shaved with a knife, battered and split at the top. Long axis z, -.255 .. .315"""
    r_=np.random.default_rng(41); z=np.linspace(-.255,.315,n); th=np.linspace(0,2*np.pi,seg,endpoint=False); R0=np.interp(z,[-.255,-.235,-.10,.12,.25,.315],[.0100,.0118,.0142,.0162,.0196,.0206]); Z,A=np.meshgrid(z,th,indexing='ij'); r=np.broadcast_to(R0[:,None],Z.shape).copy()*1.012
    for k in range(150):                                              # each stroke of the knife takes off a long shallow slice
        z0=r_.uniform(-.27,.33); a0=r_.uniform(0,6.283); L=r_.uniform(.035,.11); dp=r_.uniform(.0002,.0013); tl=r_.normal()*1.1; da=(A-a0-tl*(Z-z0)*3+np.pi)%(2*np.pi)-np.pi; pl=(R0[:,None]*1.004-dp*np.clip(1-((Z-z0)/L)**2,-3,1))/np.maximum(np.cos(da),.2); r=np.where(np.abs(da)<1.1,-.00022*np.log(np.exp(-np.minimum(r,.05)/.00022)+np.exp(-np.minimum(pl,.05)/.00022)+1e-300),r)
    q=np.stack([Z*3,np.cos(A)*R0[:,None],np.sin(A)*R0[:,None]],-1).reshape(-1,3); r+=(.0006*fbm(q*[7,40,40],3,.5,3)+.00022*fbm(np.c_[q[:,0]*8,q[:,1:]*420],3,.6,5)).reshape(r.shape)
    ht=ss(Z,.292,.315); r+=.0016*ht*(.6+fbm(np.stack([np.cos(A)*3,np.sin(A)*3,Z*0],-1).reshape(-1,3),3,.6,8).reshape(r.shape)); r-=.0042*ss(Z,.3085,.315)**2                                         # burred over by the mallet
    bruise=ht*.9; a1=.55; sp=np.zeros_like(r); wob=lambda z:a1+.10*np.sin(z*31)+.05*np.sin(z*83)
    for s0,dep,wd in((0,.125,.0030),(np.pi,.070,.0024),(1.9,.040,.0012)): da=np.abs((A-wob(Z)-s0+np.pi)%(2*np.pi)-np.pi)*r; w=wd*np.clip((Z-(.315-dep))/dep,0,1)**.75; m=np.clip(1-da/(w*.5+1e-5),0,1)*(w>0); sp=np.maximum(sp,ss(m,0,.35)); r=r-.0085*ss(m,0,.7)
    X=r*np.cos(A); Y=r*np.sin(A); V=np.stack([X,Y,Z],-1).reshape(-1,3); pol=(.55+.45*ss(Z,.13,.22)-.45*ht).reshape(-1); F=gridfaces(n,seg,wrap=True,flip=True); chk=sp.reshape(-1); edge=np.clip((r-R0[:,None]*1.0)/.0006,0,1).reshape(-1)*.8; br=bruise.reshape(-1); end=0*br
    for q0,sg in((n-1,1),(0,-1)):
        ring=V[q0*seg:(q0+1)*seg]; prev=np.arange(q0*seg,(q0+1)*seg)
        for sc in(.965,.9,.8,.68,.55,.42,.3,.18,.08,.01):
            nv=ring*[sc,sc,1.]; nv[:,2]+=sg*(.0016*(1-sc)**.5+.0009*fbm(nv*160,3,.6,9)); d=np.abs(nv[:,0]*np.sin(wob(.315))-nv[:,1]*np.cos(wob(.315))+.0011*np.sin(nv[:,0]*330)); ck=(1-ss(d,.0007,.0016))*(sg>0); nv[:,2]-=.012*ck; m=len(V); V=np.r_[V,nv]; j=np.arange(seg); f=np.stack([prev[j],prev[(j+1)%seg],m+(j+1)%seg,m+j],-1); F=np.r_[F,f if sg>0 else f[:,::-1]]; prev=m+j; chk=np.r_[chk,ck]; pol=np.r_[pol,np.full(seg,.25)]; edge=np.r_[edge,np.zeros(seg)]; br=np.r_[br,np.full(seg,.9 if sg>0 else .3)]; end=np.r_[end,np.ones(seg)]
    wc=np.c_[V[:,2],V[:,0]+.021,V[:,1]+.008]; W=V if R is None else V@np.asarray(R).T; return obj('peg',W+np.asarray(loc),F,M['pin'],attrs=dict(wc=wc,pol=np.clip(pol,0,1),chk=chk,edge=edge,bruise=np.clip(br,0,1),end=end,rnd=np.full(len(V),.37)))
def hole(V,ch,pl):
    """the peg hole right through the pole, its lip worn oval by the peg; and the wood pressed and rubbed where the lashing sat"""
    x,y=V[:,0]-(KC[0]+PX),V[:,1]; ax=poleaxis(V[:,0]); a=np.arctan2(y,x); d=np.hypot(x/1.10,y)+.0010*pn(np.c_[np.cos(a)*2,np.sin(a)*2,0*a],3); top=V[:,2]>ax; rh=.0182; V=V.copy(); g=np.where(top,1,-1); lip=.0028*np.exp(-np.clip(d-rh,0,1)/.006); V[:,2]-=g*(lip*(d>rh-.001)+ (.0028+.043*ss(rh-d,-.0002,.0035)*1.0)*(d<=rh)); ch=np.maximum(ch,.55*ss(rh-d,.0,.004)); c2=np.abs(y-.0012*np.sin(x*90)-.0006*np.sin(x*310)); w=.0021*np.clip(1-((np.abs(x)-.018)/.085),0,1)*(np.abs(x)>.016); ck=np.where(w>0,1-ss(c2,w*.4,w+.0002),0)*top; V[:,2]-=.007*ck; ch=np.maximum(ch,ck)
    u=np.abs(V[:,0]-KC[0]); b=np.exp(-((u-.05)/.17)**4); rib=np.sin((V[:,0]+.22*y)*2*np.pi/.0165+.8*np.sin(y*40)); V[:,2]-=g*b*.00042*np.clip(rib+.5*pn(np.c_[V[:,0]*60,y*30,0*y],6),0,1)*np.clip(.5+1.3*pn(np.c_[V[:,0]*17,y*25,0*y],8),0,1.4)*(d>rh+.004); pl=np.clip(np.maximum(pl,.9*np.exp(-((d-rh)/.018)**2))+.45*b,0,1); return V,ch,pl
def build(M,pull=0.,hero=True,mode='tied'):
    """mode: tied | loose (peg out, yoke slipped off and leaning on the pole) | bare (no yoke: only the pole and its empty hole)"""
    free=mode!='tied'
    """M: dict of wood materials: old, pole, yoke, peg, wheel"""
    # ---- pole
    x=np.r_[np.linspace(-.85,1.9,330)[:-1],np.linspace(1.9,3.0,420 if hero else 160)] if not free else np.r_[np.linspace(-.85,1.9,330)[:-1],np.linspace(1.9,2.56,200)[:-1],np.linspace(2.56,2.71,300)[:-1],np.linspace(2.71,3.0,110)]; r=np.interp(x,[-.85,.5,2.2,3.0],[.057,.053,.0435,.0415]); P=np.c_[x,.012*np.sin(x*2.1)*(x<2.2)*ss(2.2-x,0,.5),poleaxis(x)]
    piece('pole',P,(0,1,0),r,r*np.interp(x,[-.85,1,3],[.95,1,1]),M['pole'],2.15,(420 if free else 220) if hero else 90,.0016,.0036,18,mod=hole if free else None,pol=lambda V:ss(V[:,0],2.62,2.82)*.75+.35*ss(V[:,0],1.2,1.7)*(1-ss(V[:,0],2.0,2.25)),chk_w=.0019,bev=.006)
    # ---- yoke
    n0=set(bpy.data.objects)
    y=np.linspace(-.80,.80,520 if hero else 220); ay=np.abs(y); z=KC[2]+ZY+.052*np.exp(-((ay-.44)/.15)**2)+.028*ss(ay,.62,.80)-.006*0; bz=np.interp(ay,[0,.24,.34,.44,.56,.66,.80],[.0450,.0450,.0490,.0435,.049,.045,.034]); ax=np.interp(ay,[0,.24,.44,.8],[.0455,.0455,.0460,.036])
    neck=lambda V:np.clip(np.exp(-((np.abs(V[:,1])-.44)/.15)**2)*ss(-(V[:,2]-(KC[2]+ZY+.05)),-.03,.03)*1.2+.40*np.exp(-((np.abs(V[:,1])-.44)/.22)**2)+.5*ss(np.abs(V[:,1]),.66,.78),0,1)
    piece('yoke',np.c_[np.full(len(y),KC[0]),y,z],(1,0,0),ax,bz,M['yoke'],2.5,240 if hero else 80,.0016,.0040,18,straight=(KC+[0,0,ZY],(0,1,0),(1,0,0),(0,0,1)),pol=neck,chk_w=.0017,bev=.007)
    for s in(-1,1):
        t=np.linspace(0,1,90); yy=s*.44+.145*np.cos(np.pi*(1-t))*np.minimum(1,1); dz=-.46*np.sin(np.pi*t)**.55; bw=np.c_[np.full(90,KC[0])+.02*np.sin(t*5+s),yy,KC[2]+ZY+.085+dz+.02*rg.normal()*t]; bw=np.r_[[bw[0]+[0,0,.03]],bw,[bw[-1]+[0,0,.025]]]
        piece('bow',bw,(1,0,0),.0115,.0115,M['yoke'],2.2,20,.0006,.0022,2,pol=lambda V:.75*ss(-V[:,2],-1.0,-.8),bev=.002)
        for k in(0,-1): p=bw[k]; piece('bowpin',line(p+[-.034,rg.normal()*.003,-.008],p+[.034,rg.normal()*.003,-.010],14),(0,1,0),.0042,.0042,M['peg'],2.4,12,.0004,.001,0,bev=.0015)
    if free:
        from knotsim import YDROP as D; new=[o for o in bpy.data.objects if o not in n0]; dv=D['d']/np.linalg.norm(D['d']); s_=np.array([1.,0,0])*1.; s_-=dv*(s_@dv); s_/=np.linalg.norm(s_); a_=np.radians(-28); u_=np.cross(s_,dv); s2=s_*np.cos(a_)+u_*np.sin(a_); u2=np.cross(s2,dv); R=np.stack([s2,dv,u2],1)
        for o in new:
            if mode=='bare': bpy.data.objects.remove(o); continue
            v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',v); v=(v.reshape(-1,3)-KC-[0,0,ZY])@R.T+KC+D['c']; o.data.vertices.foreach_set('co',v.ravel()); o.data.update()
    # ---- the peg (hestor), slides up with pull
    if mode=='tied':
        tl=.075*pull; Rm=np.array([[np.cos(tl),0,np.sin(tl)],[0,1,0],[-np.sin(tl),0,np.cos(tl)]]); pv=np.array([0,0,-.16]); pegmesh(M,KC+[PX,0,.21*pull]+pv-Rm@pv,Rm)
    elif mode=='loose': dz=np.array([-.50,.86,.004]); dz/=np.linalg.norm(dz); s_=np.cross(dz,[0,0,1.]); s_/=np.linalg.norm(s_); pegmesh(M,(2.491,-0.074,.022),np.stack([s_,np.cross(dz,s_),dz],1))
    # ---- axle and wheels
    y=np.linspace(-WY-.17,WY+.17,140); piece('axle',np.c_[np.zeros(140),y,np.full(140,WR)],(1,0,0),np.where(np.abs(y)>WY-.1,.043,.056),np.where(np.abs(y)>WY-.1,.043,.056),M['old'],5,64,.0014,.004,8,bev=.006)
    dirt=lambda c:(lambda V:np.clip(ss(np.hypot(V[:,0],V[:,2]-WR),.30,.50)*.95+.10,0,1))
    for s in(-1,1):
        w=.028; th=rg.uniform(-.5,.9); ca,sa=np.cos(th),np.sin(th); W=lambda u,v,h:np.stack([u*ca-v*sa,np.full_like(u,s*WY)+s*h,WR+u*sa+v*ca],-1); edges=[-WR,-.175+rg.normal()*.01,.165+rg.normal()*.01,WR]; sd=[ca,0,sa]
        Rv=lambda v,sg:WR*(1-.0015+.0015*np.sin(3*np.arcsin(np.clip(v/WR,-1,1))+sg+s)+.0030*pn(np.c_[v*55,np.full_like(v,sg*1.3),np.full_like(v,s)])+.0030*pn(np.c_[v*14,np.full_like(v,sg*3.3),np.full_like(v,s)]))
        for k in range(3):
            lo,hi=edges[k]+.0022,edges[k+1]-.0022
            if k==1: vm=np.sqrt(WR**2-max(lo**2,hi**2))*.9985
            else: q=lo if k==2 else -hi; vm=np.sqrt(WR**2-q*q)*.9985
            v=vm*np.sin(np.linspace(-np.pi/2,np.pi/2,230))*.9995; ve=v
            if k==1: # rounded ends follow the rim
                l_,h_=np.full(230,lo),np.full(230,hi); vv=np.linspace(-1,1,230); rim=np.sqrt(np.clip(WR**2-((lo+hi)/2)**2,0,1)); ex=np.abs(vv)**14; v=vv*vm; hw=(hi-lo)/2; tail=np.linspace(0,1,26)[1:]; v=np.r_[-(vm+(rim-vm)*tail[::-1]),v,vm+(rim-vm)*tail]; h2=np.sqrt(np.clip(WR**2-v**2,0,1)); l_=np.maximum(lo,-h2); h_=np.minimum(hi,h2)
            elif k==2: l_=np.full(230,lo); h_=np.maximum(np.sqrt(np.clip(Rv(v,1)**2-v**2,0,1)),lo+.004)
            else: h_=np.full(230,hi); l_=np.minimum(-np.sqrt(np.clip(Rv(v,2)**2-v**2,0,1)),hi-.004)
            piece('wheel',W(np.zeros_like(v),v,np.full_like(v,rg.normal()*.0022)),sd,(h_-l_)/2,w+rg.normal()*.0015,M['wheel'],11,260,.0024,.0030,10,dirt=dirt(0),off=(h_+l_)/2,chk_w=.0030,bev=.006)
        for q in(-1,1):
            hw=.40; u=np.linspace(-hw,hw,150); piece('batten',W(u,np.full(150,q*.235)+.012*np.sin(u*4+q),np.full(150,w+.010)),[-sa,0,ca],np.interp(np.abs(u),[0,hw],[.040,.030]),.017,M['old'],6,60,.0013,.003,4,dirt=dirt(0),bev=.005)
            for uu in(-.33,-.24,-.09,.08,.23,.32):
                c=W(np.array([uu]),np.array([q*.235+rg.normal()*.007]),np.array([0.]))[0]; piece('wpeg',line(c+[0,s*.0,0],c+[rg.normal()*.002,s*(w+.031+rg.uniform(0,.006)),0],8),(1,0,0),.0085,.0085,M['peg'],2.6,14,.0005,.001,0,bev=.002)
        yy=np.linspace(-.085,.105,60); piece('hub',np.c_[np.zeros(60),s*WY+s*yy,np.full(60,WR)],(1,0,0),np.interp(yy,[-.085,-.05,.05,.105],[.086,.100,.096,.078]),np.interp(yy,[-.085,-.05,.05,.105],[.086,.100,.096,.078]),M['old'],2.1,120,.0014,.0035,9,chk_w=.003,bev=.007,dirt=lambda V:np.full(len(V),.15))
        piece('axend',line((0,s*(WY+.09),WR),(0,s*(WY+.165),WR),30),(1,0,0),.040,.040,M['wheel'],5,60,.0012,.002,4,bev=.006); piece('linch',line((.004,s*(WY+.137),WR-.085),(-.006,s*(WY+.139),WR+.098),30),(1,0,0),.0095,.0075,M['peg'],3,20,.0006,.0012,1,bev=.002)
    # ---- bed
    for s in(-1,1): piece('rail',line((-1.0,s*.40,.612),(1.02,s*.405,.618),200),(0,1,0),.034,.040,M['old'],5,70,.0014,.0045,8,bev=.006); piece('bolster',line((-.02,s*.40-.09,.565),(.02,s*.40+.09,.565),30),(1,0,0),.055,.022,M['old'],6,50,.0012,.003,3)
    for xx in(-.88,-.05,.86): piece('cross',line((xx,-.56,.672),(xx+rg.normal()*.012,.56,.672),130),(1,0,0),.036,.024,M['old'],5,60,.0014,.004,5,bev=.006)
    ys=np.cumsum(np.r_[0,.19,.155,.18,.165,.185,.16]); ys=ys-ys[-1]/2
    for k in range(6): c=(ys[k]+ys[k+1])/2; hw=(ys[k+1]-ys[k])/2-.003; piece('plank',line((-1.03-rg.uniform(0,.06),c,.708+rg.normal()*.003),(1.01+rg.uniform(0,.05),c+rg.normal()*.006,.708+rg.normal()*.003),260,rg.normal()*.006),(0,1,0),hw,.0135,M['old'],9,110,.0016,.004,8,pol=lambda V:.35*np.exp(-((V[:,0]-.2)/.5)**2),bev=.004)
    for s in(-1,1):
        for xx in(-.86,-.3,.28,.84): piece('stake',line((xx,s*.525,.60),(xx+rg.normal()*.02,s*(.585+rg.normal()*.01),1.03+rg.uniform(-.02,.05)),70),(1,0,0),.0165,.0165,M['pole'],2.3,30,.001,.003,3,pol=lambda V:.55*ss(V[:,2],.92,1.05),bev=.004)
        for z in(.80,.90,.985): p=line((-1.0-rg.uniform(0,.05),s*(.53+.0+(z-.6)*.13+.028*rg.choice([-1,1])),z+rg.normal()*.008),(1.0+rg.uniform(0,.07),s*(.53+(z-.6)*.13+.024),z+rg.normal()*.012),150,rg.normal()*.012); p[:,1]+=.007*np.sin(p[:,0]*6+z*50); piece('side',p,(0,0,1),np.interp(p[:,0],[-1,1],[.016,.012]),np.interp(p[:,0],[-1,1],[.016,.012]),M['pole'],2.1,30,.0011,.004,3,pol=lambda V,z=z:.5*(z>.95)+0*V[:,0],bev=.003)
    if True: # forked prop under the pole
        px=1.98; zt=poleaxis(px); piece('prop',np.r_[line((px-.05,.02,.0),(px,0,zt-.16),90)],(1,0,0),np.linspace(.037,.031,90),np.linspace(.037,.031,90),M['pole'],2.1,60,.0015,.006,5,bev=.005,dirt=lambda V:ss(-V[:,2],-.22,0))
        for s in(-1,1): piece('fork',np.c_[np.linspace(px,px+.012,40),s*np.linspace(.0,.082,40)**1.0,zt-.185+.27*np.linspace(0,1,40)**1.35],(1,0,0),np.linspace(.027,.018,40),np.linspace(.027,.018,40),M['pole'],2.1,40,.0012,.004,2,bev=.004)
