"""Close places, second pass: "source" (a small spring clinging to wet rock), "reedtops", "ground"."""
from scenes import *
from scenes2 import *
from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt
def rockmap(n,m,x0,x1,z0,z1):
    """depth of the rock face on a grid: beds and joints, a crack, ledges under it"""
    x=np.linspace(x0,x1,n); z=np.linspace(z0,z1,m); X,Z=np.meshgrid(x,z,indexing='ij'); q=Z+.34*X+.26*pn(X*1.1,Z*1.1,0,191)+.09*pn(X*3.4,Z*3,0,190); u=q/.46+.9*pn(q*1.6,0,0,192); bed=np.floor(u); fr=u-bed; w=X*.95+Z*.35+1.3*pn(bed*5.1,0,3.,193)+.75*pn(X*1.5,Z*2.,0,194); col=np.floor(w); fc=w-col; h=lambda a,b,k:(np.sin(a*127.1+b*311.7+k*74.7)*43758.5453)%1.
    off=.20*(h(bed,col,1.)-.5)+.13*(h(bed,0*bed,2.)-.5); worn=(.075*np.exp(-fr/.07)+.03*np.exp(-(1-fr)/.05))*(.35+.9*ss(pn(X*1.3,Z*1.3,0,198),-.3,.4))+.07*np.exp(-np.minimum(fc,1-fc)/.03)*(h(col,bed,3.)>.62)
    y=3.55+.34*Z+.42*pn(X*.6,Z*.6,0,195)+off+worn+.15*fbm(X*2.2,Z*2.4,0,5,.55,seed=196)-.03*np.clip(fbm(X*4,Z*4,0,4,.5,seed=197,ridge=True)-.7,0,2)+.005*fbm(X*26,Z*26,0,4,.55,seed=199)
    cx=.02+.30*(Z-.98)+.03*pn(Z*9,0,0,200); g=X-cx; wd=(.040*np.exp(-((Z-1.02)/.17)**2)+.013*ss(Z,.85,.95)*ss(Z,2.3,1.5))*(1+.75*pn(Z*11,X*5,0,208)+.4*pn(Z*31,X*9,0,209)); y=y+.55*np.exp(-(g/(wd+1e-3))**4)*(wd>.004)          # the crack
    zn=np.exp(-((X-.05)/.55)**2)*ss(Z,1.0,.86); y=y-zn*(.86*(.98-Z)+.085*fbm(X*6.5,Z*7.5,0,4,.55,seed=205))-.10*np.exp(-((X-.02)/.30)**2-((Z-.72)/.07)**2)-.045*np.exp(-((X+.10)/.26)**2-((Z-.42)/.06)**2)-.06*np.exp(-((X-.25)/.20)**2-((Z-.25)/.06)**2); return x,z,X,Z,gaussian_filter(y,.8)
def trace(r,x,z,Y,src,N=2600,T=620,dt=.004,mu=2.6):
    """drops of water run down the rock under their own weight, leave it where it falls away and land again lower down"""
    n,m=Y.shape; dx,dz=x[1]-x[0],z[1]-z[0]; Ys=gaussian_filter(Y,1.3); gx,gz=np.gradient(Ys,dx,dz); f=lambda A,p:map_coordinates(A,[(p[:,0]-x[0])/dx,(p[:,2]-z[0])/dz],order=1,mode='nearest')
    cx=np.array([-.045,-.015,.01,.05]); p=np.stack([src[0]+cx[r.choice(4,N,p=[.18,.42,.28,.12])]+r.normal(0,.008,N),np.zeros(N),src[1]+r.uniform(-.045,.05,N)],-1); p[:,1]=f(Ys,p)-.004; v=np.stack([r.normal(0,.05,N),-.25+0*p[:,0],0*p[:,0]],-1); on=np.zeros((n,m)); Tr=np.zeros((T,N,3),np.float32); At=np.zeros((T,N),bool)
    for i in range(T):
        v[:,2]-=9.81*dt; v+=r.normal(0,.03,(N,3)); p=p+v*dt; y=f(Ys,p); a=p[:,1]>y-.007; nn=np.stack([f(gx,p),-np.ones(N),f(gz,p)],-1); nn/=np.linalg.norm(nn,axis=1)[:,None]; vn=(v*nn).sum(1); hit=a&(vn<0); v=np.where(hit[:,None],v-nn*vn[:,None]*1.02,v); v=np.where(a[:,None],v*(1-mu*dt*2),v); p[:,1]=np.where(a,np.minimum(p[:,1],y-.002),p[:,1])
        cl=(~a)&(p[:,1]>y-.05); v[cl,1]+=2.2*dt          # water clings
        k=p[:,2]>.0; Tr[i]=np.where(k[:,None],p,np.nan); At[i]=a; q=a&k; ii=((p[q,0]-x[0])/dx).astype(int).clip(0,n-1); jj=((p[q,2]-z[0])/dz).astype(int).clip(0,m-1); np.add.at(on,(ii,jj),1/np.maximum(np.linalg.norm(v[q],axis=1),.15))
    return on,Tr,At
def source(O):
    t=float(O.get('t',0)); r=np.random.default_rng(int(O.get('seed',7))); S=sky.world(38.,-122.,strength=.15,sun=6.,suncol=(1,.86,.66),aerosol=1.,cloud=.6,glow=.1,fill=1.,seed=1.,sat=.45); HAZE['on']=False; C=(-.42,0.,.93); cam(C,8.,-9.6,50,3.0,4.)
    n,m=1300,900; x,z,X,Z,Y=rockmap(n,m,-2.6,3.0,-.45,2.4); on,Tr,At=trace(r,x,z,Y,(.04,1.0)); film=gaussian_filter(on,2.4); film/=np.percentile(film[film>film.max()*.02],85); film=np.clip(film,0,1.6); wet=np.clip(np.maximum(gaussian_filter((on>0)*1.,16)*3.2,ss(gaussian_filter((on>0)*1.,34),.03,.22)),0,1); wet=np.maximum(wet,1.1*np.exp(-((X-.06)/(.50+.12*pn(Z*5,0,0,206)))**4)*ss(Z+.12*pn(X*5,0,0,207),1.30,1.0)); wet=np.maximum(wet,ss(Z+.10*pn(X*2.4,0,0,201)+.05*fbm(X*7,Z*7,0,3,seed=202),.26,.06))
    dry=ss(film,.0,.05); rk=wetrock('wetrock',.0); wl=obj('wall',np.stack([X,Y,Z],-1).reshape(-1,3),gridfaces(n,m,flip=True),rk,attrs=dict(wet=wet.ravel(),up=np.clip(np.gradient(gaussian_filter(Y,3),z[1]-z[0],axis=1)*.8,0,1).ravel()))
    # the film: a skin a few millimetres over the rock wherever water ran
    fl=film>.03; g=gridfaces(n,m,flip=True); fm=fl.ravel(); keep=fm[g].any(1); lump=.0045*np.clip(film,0,1)*(1+.8*pn(X*34,Z*13+t*6,t,203)+.6*pn(X*80,Z*26+t*11,t*2,204)); Yf=gaussian_filter(Y,1.4)-.0008-lump; Yf=np.where(fl,Yf,Y+.004); G=np.gradient(gaussian_filter(Y,2.),z[1]-z[0],axis=1); fast=ss(-G,.2,-.5)*0+ss(np.abs(G),.55,.05)
    idx=np.unique(g[keep]); inv=-np.ones(n*m,int); inv[idx]=np.arange(len(idx)); white=(ss(film,.35,1.3)*fast).ravel(); obj('film',np.stack([X,Yf,Z],-1).reshape(-1,3)[idx],inv[g[keep]],filmmat(t),attrs=dict(thick=np.clip(film,0,1).ravel()[idx],white=white[idx]))
    # where it falls clear of the rock: torn thin veils, laid through the places the drops flew
    fa=~At&np.isfinite(Tr[...,0]); q=Tr[fa]; ii=((q[:,0]-x[0])/(x[1]-x[0])).astype(int).clip(0,n-1); jj=((q[:,2]-z[0])/(z[1]-z[0])).astype(int).clip(0,m-1); c=np.zeros((n,m)); cy=np.zeros((n,m)); np.add.at(c,(ii,jj),1.); np.add.at(cy,(ii,jj),q[:,1]); g3=lambda A:gaussian_filter(A,(1.6,5.)); c3=g3(c); yv=gaussian_filter(cy,(4,7))/np.maximum(gaussian_filter(c,(4,7)),1e-6); c3/=np.percentile(c3[c3>c3.max()*.03],80); c3=np.clip(c3,0,1.4); vl=(c3>.10)&(yv<Y-.004); keep=vl.ravel()[g].all(1); idx=np.unique(g[keep]); inv=-np.ones(n*m,int); inv[idx]=np.arange(len(idx))
    Yv=yv+.006*pn(X*30,Z*7+t*5,t,218)+.003*pn(X*75,Z*16+t*9,t,219); obj('veil',np.stack([X,Yv,Z],-1).reshape(-1,3)[idx],inv[g[keep]],veilmat(t),attrs=dict(thick=c3.ravel()[idx]))
    # threads, drips and drops
    W=Bag(); D=[]; T,N=At.shape
    for k in range(N):
        a=~At[:,k]&np.isfinite(Tr[:,k,0]); e=np.flatnonzero(np.diff(np.r_[0,a.astype(int),0])); 
        for i,j in e.reshape(-1,2):
            if j-i<9: continue
            P=Tr[i:j,k]; L=float(np.linalg.norm(np.diff(P,axis=0),axis=1).sum())
            if L<.03: continue
            if k%26==0 and len(P)>14: a0=r.integers(0,max(1,len(P)-14)); q=P[a0:a0+r.integers(12,46):2]; u=np.linspace(0,1,len(q)); q=q+np.cumsum(r.normal(0,.0011,q.shape),0); R=(.0007+.0030*r.random()**3)*(1-.55*u)*(1+.35*np.sin(np.linspace(0,L*90,len(q))+k)); v,f=tube(q,np.clip(R,.0003,1),5); W.add(v,f)
            else: s=r.integers(0,j-i,max(1,int(L*6))); D.append(P[s]+r.normal(0,.005,(len(s),3)))
    wm=glassmat('threads'); W.obj('threads',wm,link=True); D=np.concatenate(D) if D else np.zeros((0,3)); end=[Tr[np.flatnonzero(np.isfinite(Tr[:,k,0]))[-1],k] for k in range(N) if np.isfinite(Tr[0,k,0])]; end=np.array([e for e in end if e[2]<.08]); print('falls',len(D),len(end))
    ex,ey=(np.median(end[:,0]),np.median(end[:,1])) if len(end) else (.05,3.3); k=min(420,3*len(end)+1); a=r.uniform(0,6.28,k); b=end[r.integers(0,len(end),k)] if len(end) else np.tile([ex,ey,0],(k,1)); d=r.gamma(1.4,.035,k); D=np.r_[D,np.stack([b[:,0]+np.cos(a)*d,b[:,1]-.02+np.sin(a)*d*.8,np.abs(r.normal(0,.028,k))*np.exp(-d*8)+.002],-1)]; dd,F=ico(2); dm=[obj(f'dr{i}',dd*[1,1,1+.7*i],F,wm,link=False) for i in range(2)]; scatter('drops',dm,D,np.zeros((len(D),3)),.0008+.0030*r.random(len(D))**2.5,rng=r)
    # pool
    def bed(x,y): yy=np.interp(x,X[:,0],Y[:,int((0-z[0])/(z[1]-z[0]))]); d=yy-y; rim=ss(np.hypot((x-.15)/1.55,(y-2.9)/1.25)+.16*pn(x*1.6,y*1.6,0,210),.82,1.22); return -.26*ss(d,-.05,.55)*(1-rim)-.03+.17*rim*ss(d,.1,.4)+.03*pn(x*3,y*3,0,211)+.010*fbm(x*14,y*14,0,3,seed=212)
    spl=end[r.integers(0,len(end),14)] if len(end) else np.array([[ex,ey,0]])
    def surf(x,y):
        q=0.
        for i,s in enumerate(spl): d=np.hypot(x-s[0],y-s[1]); q=q+.0012*np.exp(-d/.42)*np.sin(d*(70+9*i)-t*12-i*2.1)/(1+d*3)+.007*np.exp(-(d/.035)**2)*pn(x*45,y*45,i,213)
        return q+.0016*fbm(x*6,y*6,t*.5,3,seed=214)
    foam=lambda x,y,z:np.clip(sum(np.exp(-(np.hypot(x-s[0],(y-s[1]))/(.016+.012*(i%3)))**2) for i,s in enumerate(spl)),0,1)*(.50+.35*pn(x*28,y*28,t*2,217))
    E=earthmat(name='poolbed'); fan(bed,E,C,7.,70,r0=.7,R=5.5,h=.95,na=700,k=.0016,attrs=dict(bare=lambda x,y,z:1+0*x,wet=lambda x,y,z:ss(z,.05,.0),gravel=lambda x,y,z:ss(z,.05,-.03),rocky=lambda x,y,z:0*x))
    fan(surf,watermat(t,rip=.25,flow=(.1,-1,0),deep=(.045,.055,.036),tint=(.80,.88,.80),clear=.55,foam=True,scale=6.,silt=.2),C,7.,70,r0=.8,R=4.6,h=.95,na=1000,k=.0010,attrs=dict(depth=lambda x,y,z:z-bed(x,y),foam=foam,calm=lambda x,y,z:0*x),name='pool')
    pm=pebmat(0.,dust=.25,name='pebs'); Pb=[rock(640+i,pm,3,(1,r.uniform(.6,.9),r.uniform(.4,.7)),10,.8,'st',k=14.) for i in range(7)]+[pebble(630+i,pm) for i in range(5)]; k=5200; a=r.uniform(-1.9,2.3,k); b=r.uniform(.9,3.9,k); c=bed(a,b); q=r.random(k)<.25+.75*ss(pn(a*1.8,b*1.8,0,215),-.2,.3); a,b,c=a[q],b[q],c[q]; s=.010+.045*r.random(len(a))**4; scatter('pebs',Pb,np.stack([a,b,c+s*.15],-1),np.c_[r.normal(0,.3,(len(a),2)),r.uniform(0,6.28,len(a))],s,rng=r)
    lm=limestone('limeb',moss=.42,wz=.0,lichen=.5,base=((.15,.135,.108),(.33,.30,.24)),S=1.8)
    for i,(a,b,s) in enumerate([(-1.05,3.05,.30),(-.72,3.35,.16),(-1.25,2.35,.24),(.95,3.2,.22),(1.35,2.75,.33),(.72,3.42,.11),(-.86,2.05,.10),(1.12,2.1,.17),(-.45,3.45,.09),(.62,1.75,.07)]): rock(610+i,lm,6 if s>.15 else 5,(1.05,.85,.72),13,.9,link=True,loc=(a,b,float(bed(np.array([a]),np.array([b]))[0])+s*.30),size=s,yaw=i*1.9)
    # moss, small ferns and grass, only where the rock is damp and nearly level or in the joints
    H=gaussian_filter(Y,4); gx,gz=np.gradient(H,x[1]-x[0],z[1]-z[0]); up=gz/np.sqrt(1+gx**2+gz**2); hol=ss(gaussian_filter(Y,3)-gaussian_filter(Y,16),.0,-.03)*0+ss(gaussian_filter(Y,16)-gaussian_filter(Y,3),.03,-.02)*0; crease=ss(gaussian_filter(Y,3)-gaussian_filter(Y,18),.004,.045); damp=np.clip(gaussian_filter(wet,26)*1.5,0,1); w=np.clip(.9*ss(up,.35,.75)+.55*crease,0,1)*(.25+.75*damp)*ss(fbm(X*3.4,Z*3.4,0,4,seed=216),-.35,.25)*(gaussian_filter(film,3)<.05)*(Z>.03); w=w.ravel()
    mm=leafmat('mossleaf',(.028,.050,.007),(.080,.115,.016),(.12,.11,.025),(.16,.13,.04),dry=(.6,1.2),tr=.4,gloss=.02); Mo=[tuft(650+i,mm,n=60,h=.016,w=.0008,spread=.013,lean=1.,wind=0,seg=3) for i in range(4)]; k=38000; id=r.choice(n*m,k,p=w/w.sum()); nn=np.stack([gx,-np.ones_like(gx),gz],-1).reshape(-1,3)[id]; nn/=np.linalg.norm(nn,axis=1)[:,None]; P=np.stack([X,Y,Z],-1).reshape(-1,3)[id]+r.normal(0,.003,(k,3)); scatter('moss',Mo,P,tilt_rot(r.uniform(0,6.28,k),np.arccos(np.clip(nn[:,2],-1,1))*.85,np.arctan2(nn[:,1],nn[:,0])),r.uniform(.5,1.5,k),rng=r)
    fe=leafmat('fernleaf',(.035,.080,.014),(.075,.135,.026),(.22,.15,.05),(.28,.19,.07),dry=(.6,1.2),tr=.45,gloss=.03); Fe=[spleen(660+i,fe) for i in range(5)]; w2=(w*(crease.ravel()>.35)*(Z.ravel()>.15)); k=46; id=r.choice(n*m,k,p=w2/w2.sum()); nn=np.stack([gx,-np.ones_like(gx),gz],-1).reshape(-1,3)[id]; scatter('fern',Fe,np.stack([X,Y,Z],-1).reshape(-1,3)[id],tilt_rot(r.uniform(0,6.28,k),r.uniform(.5,.95,k),np.full(k,-1.57)),r.uniform(.5,1.25,k),rng=r)
    gm=grassmat('grasss',dry=(.2,.9),g=((.055,.095,.018),(.11,.16,.035))); Tt=[tuft(680+i,gm,n=40,h=[.10,.17][i%2],w=.0014,spread=.02,lean=.95,wind=.05) for i in range(5)]; k=70; id=r.choice(n*m,k,p=w2/w2.sum()); scatter('gw',Tt,np.stack([X,Y,Z],-1).reshape(-1,3)[id],tilt_rot(r.uniform(0,6.28,k),r.uniform(.3,.7,k),np.full(k,-1.57)),r.uniform(.6,1.3,k),rng=r)
    dl=leafmat('dead',(.30,.17,.06),(.42,.27,.10),(.24,.13,.05),(.36,.22,.09),tr=.2); dv=[]
    for i in range(4): B=Bag(); realleaves(B,np.random.default_rng(690+i),np.zeros((1,3)),np.array([[1.,0,0]]),.055,flat=True); dv.append(B.obj(f'dead{i}',dl))
    k=130; a=r.uniform(-1.6,1.9,k); b=r.uniform(1.3,3.3,k); c=np.maximum(bed(a,b),.0)+.006; scatter('dead',dv,np.stack([a,b,c],-1),np.c_[r.normal(0,.22,(k,2)),r.uniform(0,6.28,k)],r.uniform(.5,1.1,k),rng=r)
    # broken shade from a tree behind us
    bk=bark(); pl=leafmat('planel',(.075,.125,.022),(.14,.20,.04),(.26,.24,.06),(.33,.27,.08),dry=(.6,1.2),tr=.5); Tr2=[tree(700+i,pl,bk,H=5.5,nleaf=20000,size=.10) for i in range(1)]; scatter('trl',Tr2,np.array([(-4.95,-1.6,-.4),(-6.1,1.6,-.2)]),tilt_rot(np.array([1.,2.2]),np.array([.10,.16]),np.array([0,0.])),[.74,.80],pick=np.array([0,0]))
def spleen(seed,mat,nf=9,L=.10):
    """small wall fern (spleenwort kind): thin arching fronds with round paired leaflets"""
    r=np.random.default_rng(seed); B=Bag()
    for i in range(nf):
        a=2*math.pi*i/nf+r.normal(0,.3); l=L*r.uniform(.6,1.25); n=15; u=np.linspace(0,1,n); el=r.uniform(.7,1.2)-r.uniform(.9,1.6)*u**1.3; az=a+r.normal(0,.5)*u; D=np.stack([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)],-1); P=np.cumsum(D,0)*l/n; v,f=tube(P,np.linspace(.0007,.0002,n),4); B.add(v,f,dry=1.,u=1.,lf=.5); side=nrm(np.cross(D,[0,0,1.])); upv=np.cross(side,D); dr=r.random()**2
        for k in range(1,n):
            for sg in(-1,1):
                w=l*.085*np.interp(u[k],[0,.25,.6,1],[.7,1,.9,.35])*r.uniform(.8,1.2); o=nrm(side[k]*sg+D[k]*.25+upv[k]*r.normal(0,.2)); th=np.linspace(0,2*np.pi,8,endpoint=False); c=P[k]+o*w*1.05; rim=c+np.cos(th)[:,None]*o*w+np.sin(th)[:,None]*D[k]*w*.62; V=np.r_[[c+upv[k]*w*.15],rim]; B.add(V,np.array([[0,j+1,(j+1)%8+1] for j in range(8)]),dry=float(np.clip(dr+.2*r.random(),0,1)),u=1.,lf=float(r.random()))
    return B.obj(f'spleen{seed}',mat)
def wetrock(name,wz):
    """limestone that turns dark and shiny with the attribute wet"""
    m=limestone(name,moss=.0,wz=-9.,lichen=.45,base=((.15,.132,.104),(.32,.285,.225)),S=1.5); T=m.node_tree; b=[x for x in T.nodes if x.type=='BSDF_PRINCIPLED'][0]; t=NT.__new__(NT); t.m=m; t.t=T; t.w=False; col=b.inputs['Base Color'].links[0].from_socket; P=t.pos(); w=t.map(t.add(t.attr('wet'),t.mul(t.sub(t.noise(P,9.,6,.65),.5),.55)),.28,.62); alg=t.map(t.noise(P,5.,6,.65),.46,.62); d=t.mix(1.,col,(.27,.255,.215),'MULTIPLY'); d=t.mix(t.mul(alg,.55),d,(.020,.026,.009)); d=t.mix(t.mul(t.map(t.noise(P,3.1,5,.6),.54,.64),.45),d,(.075,.042,.016)); c=t.mix(w,col,d); t.set(b.inputs['Base Color'],c); t.set(b.inputs['Roughness'],t.mix(w,(.86,)*3,t.mix(t.noise(P,60,4),(.10,)*3,(.34,)*3))); t.set(b.inputs['Coat Weight'],t.mul(w,.35)); return m
def filmmat(t_):
    m=mat('filmw'); th=m.attr('thick'); wh=m.attr('white'); X,Y,Z=m.sep(m.pos()); q=m.xyz(X,m.mul(Y,.4),m.add(m.mul(Z,.28),t_*.7)); a=m.noise(q,70.,5,.65,.4); b=m.noise(q,190.,4,.6); nb=m.bump(m.add(a,m.mul(b,.35)),.0035,.9); fr=m.n('Fresnel',{'IOR':1.333,'Normal':nb}); cl=m.n('MixShader',{0:m.mul(fr,m.map(th,.02,.12)),1:m.n('BsdfTransparent',{0:(.97,.98,.97)}),2:m.n('BsdfGlossy',{'Roughness':.05,'Normal':nb})}); w=m.n('MixShader',{0:.5,1:m.n('BsdfDiffuse',{0:(.70,.70,.67)}),2:m.n('BsdfTranslucent',{0:(.72,.72,.69)})}); k=m.mul(m.map(m.add(m.mul(wh,.9),m.mul(m.sub(a,.5),2.0)),  .60,1.25),.46); return m.end(m.n('MixShader',{0:k,1:cl,2:w}))
def veilmat(t_):
    """a falling skin of water: clear, wrinkled, torn at the edges, white only in streaks"""
    m=mat('veil'); th=m.attr('thick'); X,Y,Z=m.sep(m.pos()); q=m.xyz(X,m.mul(Y,.3),m.add(m.mul(Z,.10),t_*.5)); a=m.noise(q,85.,6,.68,.5); b=m.noise(m.xyz(X,m.mul(Y,.3),m.add(m.mul(Z,.35),t_*1.2)),55.,5,.65,.6); nb=m.bump(m.add(a,m.mul(b,.8)),.006,1.); cover=m.map(m.add(th,m.mul(m.sub(b,.5),2.2)),.34,.52); cl=m.n('MixShader',{0:m.m2('MINIMUM',m.mul(m.n('Fresnel',{'IOR':1.45,'Normal':nb}),1.6),1.),1:m.n('BsdfTransparent',{0:(.93,.95,.94)}),2:m.n('BsdfGlossy',{'Roughness':.07,'Normal':nb})}); w=m.n('MixShader',{0:.55,1:m.n('BsdfDiffuse',{0:(.80,.80,.78)}),2:m.n('BsdfTranslucent',{0:(.84,.84,.81)})}); st=m.mul(m.map(m.add(m.mul(th,.30),a),.62,.84),.58); return m.end(m.n('MixShader',{0:cover,1:m.n('BsdfTransparent',{0:(1,1,1)}),2:m.n('MixShader',{0:st,1:cl,2:w})}))
def glassmat(name):
    m=mat(name); lw=m.n('LayerWeight',{'Blend':.35},out=1); return m.end(m.n('MixShader',{0:m.n('Fresnel',{'IOR':1.4}),1:m.n('MixShader',{0:m.mul(lw,.55),1:m.n('BsdfTransparent',{0:(.96,.97,.96)}),2:m.n('BsdfTranslucent',{0:(.80,.80,.77)})}),2:m.n('BsdfGlossy',{'Roughness':.03})}))
# ============================================================ reedtops
def reedtops(O):
    """plumes against the evening sky from low down; two stand above the rest"""
    t=float(O.get('t',0)); wind=float(O.get('wind',.7)); r=np.random.default_rng(int(O.get('seed',11))); el,az=4.5,-13.; S=sky.world(el,az,strength=.13,sun=6.,suncol=(1,.60,.30),aerosol=1.0,ozone=3.,cloud=.9,cth=.54,cscale=1.5,lit=(15.,6.6,3.2),shade=(2.5,2.3,3.5),glow=.45,glowcol=(1,.50,.20),fill=2.0,sat=.95,seed=float(O.get('skyseed',6.1)),cpow=3.); HAZE['on']=False
    C=(0.,0.,1.15); cam(C,0.,13.3,85,5.4,3.2); R=reedset(t,wind,9,3,seed0=20,lod=1.5); hv=math.tan(math.radians(12.)); 
    n=230; y=r.uniform(5.,9.5,n); x=r.uniform(-1,1,n)*(y*.27+.35); k=.40+.9*pn(x*1.3,y*1.1,0,221)+.25*ss(np.abs(x+.1),.3,1.2); m=r.random(n)<k; x,y=x[m],y[m]; top=1.15+y*np.tan(np.radians(9.+3.2*pn(x*1.5,y*.8,0,222)+r.normal(0,1.7,len(x)))); P=np.stack([x,y,top-2.55],-1); plantreeds('tops',R,P,r,t,wind,.15,scale=(.9,1.08),lean=.08)
    H=[reed(301,bpy.data.materials['reed'],t,phase=.4,wind=wind,H=2.95,lod=2.4),reed(304,bpy.data.materials['reed'],t,phase=1.5,wind=wind*.9,H=2.95,lod=2.4)]; scatter('hero',H,np.array([(-.42,5.25,.04),(.03,5.45,-.03)]),tilt_rot(np.array([.2,.05]),np.array([.03,.05]),np.array([.2,2.6])),[1.,1.],pick=np.array([0,1]))
    gm=grassmat(); 
# ============================================================ ground
def paint(o,vals):
    for a,v in vals.items(): o.data.attributes.new(a,'FLOAT','POINT').data.foreach_set('value',np.full(len(o.data.vertices),v,np.float32))
def goldenmat(name,rough=.10,dirt=.45,rel=1.,ham=.35):
    """the film's own gold (sets/gold) laid over a thing's own relief, dull and a little dirty in the hollows"""
    import gold; t=mat(name); P=t.pos(); g=t.t.nodes.new('ShaderNodeGroup'); g.node_tree=gold.gold_group(); a=t.noise(P,38.,7,.62); b=t.noise(P,170.,5,.65); up=t.up(); pt=t.n('NewGeometry',out='Pointiness'); di=t.m2('MAXIMUM',t.m2('MAXIMUM',t.map(a,.52,.34,0,.85),t.map(pt,.49,.44,0,1.)),t.map(up,.0,-.7,0,.8))
    for k,v in(('Vector',P),('Height',t.add(t.mul(a,.0035*rel),t.mul(b,.0009*rel))),('Hammer',ham),('Dirt',di),('Rough',rough),('Fine',1.)): t.set(g.inputs[k],v)
    sh=t.n('MixShader',{0:t.add(t.mul(di,dirt),max(0.,dirt-.45)*.5),1:g.outputs[0],2:t.n('BsdfDiffuse',{0:(.17,.105,.05)})}); return t.end(sh)
def ground(O):
    """key gold=none | pebble | clod (the pebble and the clod)"""
    st=O.get('gold','none'); r=np.random.default_rng(int(O.get('seed',12))); el,az=24.,-62.; S=sky.world(el,az,strength=.13,sun=6.6,suncol=(1,.80,.56),aerosol=1.3,cloud=.6,cth=.55,glow=.2,fill=1.2,seed=2.); haze(S,900.,(.55,.58,.60),(1.2,1.0,.75),pw=3.,h=200.,k=.85); C=(0.,0.,.30); foc=1.52; cam(C,0.,-9.3,85,foc,9.); PX,CX=-.135,.150; PY,CY=1.50,1.56
    pth=lambda y:.03+.10*np.sin(y*.55+.4)-.02*y
    def hf(x,y):
        u=x-pth(y); w=np.abs(u)/(.30+.03*pn(y*1.7,0,0,230)); z=-.030*np.exp(-w**2*1.1)+.012*pn(x*2.2,y*2.2,0,231)+.006*fbm(x*9,y*9,0,4,.55,seed=232)*(1.3-ss(w,1.3,.4)*.8)+.0022*fbm(x*45,y*45,0,4,.6,seed=233)
        for a,b,s,k in((-.03,1.30,1.,1.),(.05,1.78,1.,-1.),(-.05,2.25,1.,1.),(.07,.98,1.,-1.),(.02,2.75,1.,-1.)): c=x-pth(b)-a; d=y-b; z=z-.0065*np.exp(-(((c+.18*k*d)/.042)**2+(d/.115)**2)**2)+.004*np.exp(-((np.hypot((c+.18*k*d)/.055,d/.135)-1.05)/.16)**2)   # worn footfalls
        z=z+.10*ss(x,.55,1.6)+.05*ss(np.abs(u),.5,1.4)*pn(x*3,y*3,0,234); far=ss(y,9,60); return z+far*(1.2+2.5*fbm(x/30,y/30,0,4,seed=235))+ss(y,60,900)*(55+45*fbm(x/260,y/260,0,5,seed=236))
    bare=lambda x,y,z:np.clip(ss(np.abs(x-pth(y))+.12*pn(x*4,y*4,0,237),.75,.36)+.45*ss(pn(x*1.3,y*1.3,0,238),-.1,.3)*(y<12),0,1)
    E=earthmat(name='path',far=True,grass=((.15,.135,.045),(.33,.255,.105))); fan(hf,E,C,0,30,r0=.55,R=3000,h=.30,na=1100,k=.00075,kmax=.010,attrs=dict(bare=bare,wet=lambda x,y,z:0*x,gravel=lambda x,y,z:0*x,rocky=lambda x,y,z:0*x))
    h1=lambda x,y:float(hf(np.array([x]),np.array([y]))[0]); pm=pebmat(-9.,dust=.55,name='pebp',S=6.); St=[rock(850+i,pm,4,(1,r.uniform(.65,.95),r.uniform(.45,.75)),11,.55,'st',k=11.) for i in range(9)]+[pebble(860+i,pm,4) for i in range(5)]
    k=9000; y=.6+r.random(k)**1.5*6; x=r.uniform(-.27,.27,k)*y*1.05; u=np.abs(x-pth(y)); q=r.random(k)<.12+.75*ss(pn(x*3.2,y*3.2,0,239)+.3*ss(u,.15,.4),.0,.5); x,y=x[q],y[q]; s=.0016+.0042*r.random(len(x))**2+.018*r.random(len(x))**14; q=(np.hypot(x-PX,y-PY)>.045+s)&(np.hypot(x-CX,y-CY)>.10+s); x,y,s=x[q],y[q],s[q]; scatter('grit',St,np.stack([x,y,hf(x,y)+s*.12],-1),np.c_[r.normal(0,.3,(len(x),2)),r.uniform(0,6.28,len(x))],s,rng=r)
    # the pebbles on the left; the first is the one he picks up
    peb=[(PX,PY,.040),(PX-.085,PY+.065,.023),(PX+.075,PY+.040,.0135),(PX-.060,PY-.060,.0115),(PX+.030,PY-.055,.0075),(PX-.115,PY-.01,.010),(PX+.095,PY+.085,.018)]
    gm=goldenmat('goldpeb',.17,.5,.7,.25) if st!='none' else None
    for i,(a,b,s) in enumerate(peb): rock(880+i,gm if gm and i==0 else pebone(i),6 if i==0 else 5,(1.,.80,.60),14,.42,link=True,loc=(a,b,h1(a,b)+s*.32),size=s,yaw=i*1.3+.3,k=13.)
    # the clod: ploughed earth broken off with its roots
    d,F=ico(7); dd=d*[1,.86,.74]; rq=np.random.default_rng(3); Nn=nrm(rq.normal(size=(15,3))); hh=rq.uniform(.60,.98,15); ct=d@Nn.T; qq=np.c_[np.where(ct>.05,hh/np.maximum(ct,.05),9.),np.full(len(d),1.08)]; rad=-np.log(np.exp(-15.*qq).sum(1))/15.; w1=d+.25*np.stack([pn(*(d*2.).T,k) for k in(246,247,248)],-1); vv=np.abs(pn(*(w1*1.5+3.).T,242)); rad=rad*(1+.10*fbm(*(d*1.7).T,3,seed=241)-.10*np.exp(-(vv/.035)**2)*ss(pn(*(d*1.3).T,249),-.1,.3)+.080*fbm(*(d*4.).T,5 if st!='clod' else 3,.52,seed=244)+(.015 if st!='clod' else .005)*fbm(*(d*24).T,4,.6,seed=245)); cs=.088; P=dd*rad[:,None]*cs; P[:,2]=np.maximum(P[:,2],-.040); cz=h1(CX,CY)+.026; P=P+[CX,CY,cz]
    cm=earthmat(name='clod') if st!='clod' else goldenmat('goldclod',.30,.60,.16,.05); o=obj('clodhero',P,F,cm); paint(o,dict(bare=1.,wet=.28,gravel=0.,rocky=0.)); em=bpy.data.materials.get('clod') or earthmat(name='clod'); Cl=[]
    for i in range(7): q=rock(890+i,em,4,(1,.85,.75),10,1.5,'crumb',k=12.); paint(q,dict(bare=1.,wet=.22,gravel=0.,rocky=0.)); Cl.append(q)
    k=520; a=r.uniform(0,6.28,k); fa=r.random(k)<.55; a[fa]=r.normal(-2.2,.55,fa.sum()); q=.050+r.gamma(1.1,.040,k)*np.where(fa,1.5,.8); x,y=CX+q*np.cos(a),CY+q*np.sin(a)*.9; ok=np.hypot(x-PX,y-PY)>.05; x,y,q=x[ok],y[ok],q[ok]; k=len(x); s=(.0010+.0125*r.random(k)**9+.0026*r.random(k)**2)*np.where(q>.11,.7,1.); scatter('crumb',Cl,np.stack([x,y,hf(x,y)+s*.25],-1),r.uniform(0,6.28,(k,3)),s,rng=r)
    rm=mat('root'); rm.end(rm.n('BsdfPrincipled',{'Base Color':rm.mix(rm.noise(rm.pos(),90,4),(.42,.31,.19),(.70,.57,.39)),'Roughness':.8})) if st!='clod' else None; rmat=rm.m if st!='clod' else goldenmat('goldroot',.24,.6,.2,.0); B=Bag()
    for i in range(64):                                                       # fine roots: they hang and lie, they do not loop
        q=nrm(r.normal(size=3)*[1.,.8,.55]+[-.15,-.65,-.10]); j=np.argmax(d@q); p=P[j]-q*.003; m=18; big=i<6; L=r.uniform(.045,.085) if big else r.uniform(.010,.042); u=np.linspace(0,1,m)[:,None]; D=q[None]*(1-.75*u)+np.cumsum(r.normal(0,.085,(m,3)),0)+np.array([0,0,-r.uniform(1.0,2.6)])*u**.8; c=p+np.cumsum(nrm(D),0)*L/m; c[:,2]=np.maximum(c[:,2],np.array([h1(a,b) for a,b in c[:,:2]])+.0006); w=r.uniform(.00065,.00100) if big else r.uniform(.00022,.00050); v,f=tube(c,np.linspace(w,w*.2,m),5); B.add(v,f)
        if big:
            for _ in range(4): k0=r.integers(4,14); D=nrm(c[k0+1]-c[k0])[None]+np.cumsum(r.normal(0,.22,(9,3)),0); c2=c[k0]+np.cumsum(nrm(D),0)*r.uniform(.006,.016)/9; c2[:,2]=np.maximum(c2[:,2],np.array([h1(a,b) for a,b in c2[:,:2]])+.0005); v,f=tube(c2,np.linspace(.0002,.00005,9),4); B.add(v,f)
    B.obj('roots',rmat,link=True)
    # dry stalks and grass still standing in the clod, and along the path
    gm2=grassmat('grassp',dry=(-.1,.45)); T=[tuft(900+i,gm2,n=46,h=[.05,.09,.14,.19][i%4],w=.0011,spread=.022,ears=.25*(i%2),lean=.95,wind=.15,az=.3) for i in range(8)]
    if st!='clod': scatter('cg',T[:2],np.array([(CX-.012,CY+.012,cz+.050),(CX+.03,CY+.02,cz+.044)]),np.array([[.2,-.3,0],[.1,.35,1.]]),[.75,.6],pick=np.array([0,1]))
    k=15000; y=.75+r.random(k)**1.6*13; x=r.uniform(-.29,.29,k)*y; u=np.abs(x-pth(y)); q=(r.random(k)<ss(u+.10*pn(x*5,y*5,0,250),.30,.60)*(.25+.9*ss(pn(x*2.1,y*2.1,0,251),-.25,.3)))&(np.hypot(x-CX,y-CY)>.14)&(np.hypot(x-PX,y-PY)>.12)&~((y<1.44)&(x<.05)&(x>-.30)); x,y=x[q],y[q]; scatter('pg',T,np.stack([x,y,hf(x,y)-.003],-1),yaws(r,len(x),.2),r.uniform(.5,1.3,len(x))*(1+.05*y),rng=r)
    sm=mat('strawg'); sm.end(sm.n('BsdfPrincipled',{'Base Color':sm.mix(sm.rnd(),(.50,.39,.21),(.24,.17,.09)),'Roughness':.7})); L=[]
    for i in range(5): q=np.linspace(-.5,.5,9); b=Bag(); v,f=tube(np.stack([q,.05*np.sin(q*4+i),.02*np.cos(q*5+i)],-1),.012,5); b.add(v,f); L.append(b.obj(f'str{i}',sm.m))
    k=700; y=.8+r.random(k)**1.4*5; x=r.uniform(-.27,.27,k)*y; scatter('strw',L,np.stack([x,y,hf(x,y)+.002],-1),np.c_[r.normal(0,.08,(k,2)),r.uniform(0,6.28,k)],np.stack([r.uniform(.012,.075,k),np.full(k,.06),np.full(k,.06)],-1)*[1,1.,1.],rng=r)
    F2=flora(); y=30+r.random(260)**1.5*420; x=r.uniform(-.27,.27,260)*y; scatter('bt',F2['shr']+F2['oak'][:2],np.stack([x,y,hf(x,y)-.05],-1),yaws(r,260,.05),r.uniform(.7,1.5,260),rng=r)
def pebone(i):
    c=[((.42,.33,.24),(.60,.50,.38)),((.25,.235,.215),(.40,.38,.35)),((.50,.46,.40),(.66,.62,.55)),((.33,.20,.13),(.46,.31,.21)),((.22,.21,.20),(.34,.33,.31)),((.46,.40,.31),(.58,.52,.43)),((.36,.29,.22),(.50,.42,.32))][i%7]; t=mat(f'pebone{i}'); P=t.vm('ADD',t.pos(),(i*3.1,i*1.7,0)); a=t.noise(P,42.,9,.66); b=t.noise(P,420.,5,.7); col=t.mix(t.map(a,.32,.68),*c); col=t.mix(t.map(b,.54,.70,0,.65),col,(.12,.095,.07)); v=t.map(t.m2('ABSOLUTE',t.sub(t.noise(P,30.,4,.55,.7),.5)),0,.014,1,0); col=t.mix(t.mul(v,.35),col,(.78,.74,.66)); up=t.up(); col=t.mix(t.map(t.add(up,t.mul(t.sub(a,.5),1.6)),-.1,-.6,0,.8),col,(.31,.22,.135)); return t.end(t.n('BsdfPrincipled',{'Base Color':col,'Roughness':.72,'Normal':t.bump(t.add(t.mul(a,1.),t.mul(b,.22)),.0016,.9)}))
