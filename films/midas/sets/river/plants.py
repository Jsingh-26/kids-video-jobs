"""Reeds, grasses, ferns, shrubs and trees as real geometry. Every function returns unlinked objects, made to be instanced."""
import numpy as np, math, bpy
from util import *
def nrm(a): return a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-9)
def ribbon(P,side,w,fold=0.):
    """leaf blade along P (k,3): three vertices across, folded along the midrib"""
    up=nrm(np.cross(side,np.gradient(P,axis=0))); V=np.stack([P-side*w[:,None]+up*(w*fold)[:,None],P,P+side*w[:,None]+up*(w*fold)[:,None]],1); return V.reshape(-1,3),gridfaces(len(P),3)
# ------------------------------------------------------------------ reeds (Phragmites). Local +x is downwind.
def reed(seed,mat,t=0.,phase=0.,wind=1.,plume=True,H=None,lod=1.,young=False):
    r=np.random.default_rng(seed); H=H or (r.uniform(2.1,3.05) if plume else r.uniform(1.75,2.5)); n=30; s=np.linspace(0,1,n); al=r.normal(0,.5); gust=wind*(math.sin(1.55*t+phase)+.55*math.sin(2.7*t+1.7*phase+seed)+.25*math.sin(5.1*t+2.3*phase))
    th=r.uniform(.0,.07)+(r.uniform(.10,.30)*(.6+.4*wind)+.075*gust)*s**1.7+(.35+.12*gust+r.uniform(0,.4))*np.clip((s-.84)/.16,0,1)**1.4*(1 if plume else .2); az=al*(1-s*.8)+.10*np.sin(3*s+seed)
    T=np.stack([np.sin(th)*np.cos(az),np.sin(th)*np.sin(az),np.cos(th)],-1); C=np.cumsum(T,0)*H/n; C-=C[0]; B=Bag(); top=int(n*.86) if plume else n
    R=np.interp(s,[0,.1,.8,1],[.0062,.0056,.0032,.0012])*r.uniform(.85,1.2); 
    v,f=tube(C,R,6); dry=r.uniform(.25,.8); B.add(v,f,part=0.,dry=dry,u=np.repeat(s,6),lf=r.random())
    node=np.linspace(.06,.86,13)
    for q in node: k=int(q*(n-1)); d=nrm(T[k]); v,f=tube(np.stack([C[k]-d*.006,C[k],C[k]+d*.006]),[R[k]*1.02,R[k]*1.35,R[k]*1.02],6); B.add(v,f,part=0.,dry=1.,u=q,lf=.3)
    # leaves stream to the lee side, as reeds do after days of one wind
    nl=r.integers(11,17); m=13; u=np.linspace(0,1,m); rank=r.uniform(-.5,.5)
    for i in range(nl):
        q=.16+(.70 if plume else .82)*(i+r.uniform(-.25,.25))/nl; x=q*(n-1); k=min(int(x),n-1); p0=C[k]+(C[min(k+1,n-1)]-C[k])*(x-k); L=r.uniform(.24,.52)*(1.12-.55*abs(q-.55)); W=r.uniform(.0075,.0145); a=rank+(math.pi if i%2 else 0)+math.pi/2+r.normal(0,.35); out=np.array([math.cos(a)*.75+.55*wind,math.sin(a)*.85,0]); ph=r.uniform(0,6.3); fl=.16*wind*np.sin(t*4.1+ph+phase+u*2.6)+.06*wind*np.sin(t*9.3+ph*2+u*5); droop=r.uniform(.45,1.35)*(1 if q<.7 else .7)
        up0=r.uniform(1.0,1.9); D=nrm(out[None]*(.75+.5*u[:,None])+np.array([0,0,1.])*(up0*(1-u)**1.2-droop*u**1.3)[:,None]*.8+np.array([1.,0,0])*(.35*wind*u+fl*u)[:,None]+np.array([0,1.,.6])*(fl*u*.8)[:,None])
        dr=np.clip(r.beta(1.2,2.6)+.5*(q<.35)+.1,0,1)
        if r.random()<.13: kk=r.integers(4,9); D[kk:]=nrm(np.array([.18+.3*fl[-1],r.normal(0,.2),-1.])[None]+.10*D[kk:]); dr=max(dr,.75)
        P=p0+np.cumsum(D,0)*L/m; P[0]=p0; side=nrm(np.cross(D,np.array([0.02,0.01,1.]))); tw=r.normal(0,.5)+r.normal(0,1.2)*u; nn=np.cross(side,D); side=side*np.cos(tw)[:,None]+nn*np.sin(tw)[:,None]; w=W*np.minimum(1,.45+u*5)*np.clip(1-u**2.6,0,1)**.8+.0003
        v,f=ribbon(P,side,w,.35); B.add(v,f,part=1.,dry=np.repeat(np.clip(dr+.45*np.clip(u-.7,0,1)*r.uniform(0,2.5),0,1),3),u=np.repeat(u,3),lf=r.random())
    if plume:
        k0=int(n*.85); ax=C[k0:]; na=len(ax); q=np.linspace(0,1,na); nb=int(r.integers(34,46)); lee=np.array([1.,0,0]); mb=9; U=np.linspace(0,1,mb); Br=[]; age=r.random()
        for i in range(nb):
            qi=(i/nb)**.9; x=qi*(na-1); k=min(int(x),na-2); p0=ax[k]+(ax[k+1]-ax[k])*(x-k); Lb=r.uniform(.75,1.15)*.215*np.interp(qi,[0,.15,.45,1],[.75,1.,.8,.25])*(H/2.7); a=r.uniform(-math.pi,math.pi)*(.80); o=np.array([math.cos(a),math.sin(a),0]); d0=nrm(nrm(T[k0+k])*1.25+o*r.uniform(.35,.75))
            D=nrm(d0[None]*(1-U*.55)[:,None]+lee*((.30+.55*wind+.12*gust)*U)[:,None]+np.array([0,0,-1.])*(U**1.4*r.uniform(.4,.95))[:,None]+.05*np.sin(t*3.3+i+U*3)[:,None]*np.array([0,1.,0])); P=p0+np.cumsum(D,0)*Lb/mb; Br.append(P); v,f=tube(P,np.linspace(.0008,.0003,mb),3); B.add(v,f,part=2.,dry=.6,u=.2,lf=age)
        Br=np.array(Br); ns=int(3000*lod); b=r.integers(0,nb,ns); uu=r.beta(1.5,1.15,ns)*(mb-1.01); k=uu.astype(int); fr=(uu-k)[:,None]; p=Br[b,k]*(1-fr)+Br[b,k+1]*fr; d=nrm(Br[b,k+1]-Br[b,k]); g=r.normal(size=(ns,3)); g-=d*(g*d).sum(-1,keepdims=True)*.6; p=p+g*.0062+np.array([0,0,-.004]); dd=nrm(d+.55*nrm(g)+np.array([.25*wind,0,-.25])); L=r.uniform(.007,.013,ns)[:,None]; sd=nrm(np.cross(dd,r.normal(size=(ns,3))))*r.uniform(.0008,.0014,ns)[:,None]
        V=np.stack([p,p+dd*L*.4+sd,p+dd*L,p+dd*L*.4-sd],1).reshape(-1,3); F=np.arange(ns*4).reshape(-1,4); B.add(V,F,part=2.,dry=np.repeat(r.random(ns),4),u=.0,lf=age)
        nh=3; q=np.repeat(p+dd*L*.35,nh,0); hd=nrm(np.repeat(dd,nh,0)+.75*r.normal(size=(ns*nh,3))); hl=r.uniform(.006,.012,ns*nh)[:,None]; sd=nrm(np.cross(hd,r.normal(size=(ns*nh,3))))*.00026; V=np.stack([q-sd,q+sd,q+hd*hl],1).reshape(-1,3); B.add(V,np.arange(len(V)).reshape(-1,3),part=3.,dry=.5,u=1.,lf=age)
    return B.obj(f'reed{seed}_{phase:.1f}',mat)
def reedmat():
    t=mat('reed'); part=t.attr('part'); dry=t.attr('dry'); u=t.attr('u'); lf=t.attr('lf'); rn=t.rnd(); P=t.obj(); v=t.noise(P,38.,4,.6); d=t.map(t.add(t.add(dry,t.mul(t.sub(rn,.5),.55)),t.mul(t.sub(v,.5),.5)),.15,.85)
    leafD=t.mix(d,t.mix(lf,(.075,.135,.022),(.12,.17,.035)),t.mix(lf,(.42,.31,.14),(.30,.20,.085))); leafT=t.mix(d,t.mix(lf,(.36,.52,.05),(.52,.58,.10)),t.mix(lf,(.70,.47,.17),(.52,.32,.12)))
    st=t.mix(d,(.16,.19,.05),(.46,.35,.17)); st=t.mix(t.map(v,.55,.75,0,.5),st,(.16,.09,.045)); pd=t.mix(lf,t.mix(dry,(.46,.34,.24),(.62,.50,.36)),t.mix(dry,(.33,.21,.165),(.50,.37,.28))); hair=t.mix(lf,(.97,.90,.72),(.95,.84,.63))
    c1=t.map(part,.4,.6,smooth=False); c2=t.map(part,1.4,1.6,smooth=False); c3=t.map(part,2.4,2.6,smooth=False); D=t.mix(c3,t.mix(c2,t.mix(c1,st,leafD),pd),hair); T=t.mix(c3,t.mix(c2,t.mix(c1,st,leafT),t.mix(.7,pd,(1.,.80,.46))),hair)
    k=t.mix(c3,t.mix(c2,t.mix(c1,(.05,)*3,(.52,)*3),(.68,)*3),(.74,)*3); a=t.n('MixShader',{0:k,1:t.n('BsdfDiffuse',{0:D}),2:t.n('BsdfTranslucent',{0:T})}); fz=t.n('LayerWeight',{'Blend':.25},out=0); g=t.n('BsdfGlossy',{'Color':(1,.98,.94),'Roughness':.38}); w=t.mul(t.sub(1.,c2),t.map(fz,0,1,.035,.30,smooth=False)); return t.end(t.n('MixShader',{0:w,1:a,2:g}))
# ------------------------------------------------------------------ generic blades
def tuft(seed,mat,n=60,h=.35,w=.0022,spread=.07,lean=.7,wind=.3,ears=.0,seg=6,t=0.,az=0.):
    r=np.random.default_rng(seed); u=np.linspace(0,1,seg+1)[None,:,None]; a=r.uniform(0,2*math.pi,n); rad=spread*np.sqrt(r.random(n)); p0=np.stack([rad*np.cos(a),rad*np.sin(a),np.zeros(n)],-1)[:,None]; H=h*r.uniform(.45,1.1,n)[:,None,None]; o=np.stack([np.cos(a),np.sin(a),0*a],-1)[:,None]+r.normal(0,.35,(n,1,3))*[1,1,0]; k=(lean*r.beta(1.6,2.2,n)*1.6)[:,None,None]; wv=np.array([math.cos(az),math.sin(az),0])*(wind*(1+.35*np.sin(t*2.6+r.uniform(0,1.5,n))))[:,None,None]
    d=nrm(np.array([0,0,1.])*(1-k*u**1.3*.9)+o*(k*(.25+u))+wv*u); P=p0+np.cumsum(d,1)*H/(seg+1); P-=P[:,:1]-p0; sd=nrm(np.cross(d,o+np.array([.01,.02,.0])+r.normal(0,.5,(n,1,3))))*(w*r.uniform(.6,1.4,n)[:,None,None]*np.clip(1-u**2,0.03,1)); V=np.stack([P-sd,P+sd],2).reshape(-1,3); b=np.arange(n)[:,None]*(seg+1)*2; i=np.arange(seg)[None]*2; F=np.stack([b+i,b+i+1,b+i+3,b+i+2],-1).reshape(-1,4); B=Bag(); kk=(seg+1)*2
    B.add(V,F,dry=np.repeat(r.random(n),kk),u=np.tile(np.repeat(u.ravel(),2),n),lf=np.repeat(r.random(n),kk))
    ne=int(n*ears)
    if ne:   # seed heads: a spray of small husks at the tip
        m=26; tip=P[:ne,-1]; dn=d[:ne,-1]; q=r.random((ne,m,1)); pp=tip[:,None]-dn[:,None]*(q*.07*h/.35)+r.normal(0,.0022,(ne,m,3)); dd=nrm(dn[:,None]+r.normal(0,.35,(ne,m,3))); L=.007; sd=nrm(np.cross(dd,r.normal(size=(ne,m,3))))*.0013; V=np.stack([pp,pp+dd*L*.5+sd,pp+dd*L*1.3,pp+dd*L*.5-sd],2).reshape(-1,3); B.add(V,np.arange(len(V)).reshape(-1,4),dry=1.,u=1.,lf=.2)
    return B.obj(f'tuft{seed}',mat)
def leafmat(name,g1,g2,d1,d2,dry=(.35,.8),tr=.5,gloss=.04,rough=.4,tg=(1.9,2.0,.9)):
    """leaves: fresh colours g1..g2, dry colours d1..d2; light passes through"""
    t=mat(name); d=t.map(t.add(t.attr('dry'),t.mul(t.sub(t.rnd(),.5),.7)),*dry); lf=t.attr('lf'); u=t.attr('u'); c=t.mix(d,t.mix(lf,g1,g2),t.mix(lf,d1,d2)); c=t.mix(t.map(u,0,.35,.55,0),c,(.03,.028,.012)); T=t.mix(1.,c,t.mix(d,tg,(1.5,1.25,.9)),'MULTIPLY'); a=t.n('MixShader',{0:tr,1:t.n('BsdfDiffuse',{0:c}),2:t.n('BsdfTranslucent',{0:T})}); return t.end(t.n('MixShader',{0:t.map(t.n('LayerWeight',{'Blend':.3}),0,1,gloss*.6,gloss*4,smooth=False),1:a,2:t.n('BsdfGlossy',{'Color':(1,1,1),'Roughness':rough})}))
# ------------------------------------------------------------------ ferns
def fern(seed,mat,nf=10,L=.65):
    r=np.random.default_rng(seed); B=Bag()
    for i in range(nf):
        a=2*math.pi*(i+r.uniform(-.3,.3))/nf; l=L*r.uniform(.65,1.1); n=26; u=np.linspace(0,1,n); e0=r.uniform(1.0,1.35); el=e0-(e0+r.uniform(.1,.6))*u**1.25; az=a+r.normal(0,.5)*u; D=np.stack([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)],-1); P=np.cumsum(D,0)*l/n; v,f=tube(P,np.linspace(.0028,.0006,n),4); dr=r.random()**2.2*.9; B.add(v,f,dry=.6,u=1.,lf=.5)
        side=nrm(np.cross(D,[0,0,1.])); nup=np.cross(side,D); lp=l*.23*np.interp(u,[0,.12,.3,1],[0,.55,1,.03])
        for sgn in(-1,1):
            k=np.arange(3,n); m=11; q=(np.arange(m)+.5)/m; dirp=nrm(side[k]*sgn+D[k]*.42-nup[k]*r.uniform(.05,.3)); L1=lp[k][:,None,None]; c=P[k][:,None]+dirp[:,None]*(L1*q[None,:,None])-np.array([0,0,1.])*(L1*.22*q[None,:,None]**2)
            for s2 in(-1,1):
                per=nrm(np.cross(dirp,nup[k])*s2+dirp*.35); ll=L1*.21*(1-q[None,:,None]*.82); w=dirp[:,None]*(L1/m*.40); tip=c+per[:,None]*ll-nup[k][:,None]*ll*.18; V=np.stack([c-w*.9,c+w*.7,tip+w*.35,tip-w*.25],2).reshape(-1,3); N=len(V)//4; B.add(V,np.arange(N*4).reshape(-1,4),dry=np.repeat(np.clip(dr+.25*r.random(N),0,1),4),u=1.,lf=np.repeat(r.random(N),4))
    return B.obj(f'fern{seed}',mat)
# ------------------------------------------------------------------ trees and shrubs
def leaves(B,r,P,size,aspect=.42,upb=.5,dry=None):
    n=len(P); d=nrm(r.normal(size=(n,3))+[0,0,-.25]); nn=nrm(r.normal(size=(n,3))+[0,0,upb*2]); sd=nrm(np.cross(d,nn)); up=np.cross(sd,d); L=(size*r.uniform(.6,1.25,n))[:,None]; V=np.stack([P,P+d*L*.45+sd*L*aspect+up*L*.10,P+d*L,P+d*L*.45-sd*L*aspect+up*L*.10],1).reshape(-1,3); B.add(V,np.arange(n*4).reshape(-1,4),dry=np.repeat(r.random(n) if dry is None else dry,4),u=1.,lf=np.repeat(r.random(n),4))
def realleaves(B,r,P,D,size,flat=False,asp=.42):
    """leaves with a pointed-oval outline, folded along the midrib and curled; P where the stalk joins, D the way each points"""
    n=len(P); d=nrm(D+(0 if flat else r.normal(0,.35,(n,3)))); up=nrm(r.normal(0,.05 if flat else .45,(n,3))+[0,0,1.]); sd=nrm(np.cross(d,up)); up=np.cross(sd,d); L=(size*r.uniform(.6,1.25,n))[:,None]; U=np.array([0,.14,.34,.58,.8,1.]); wv=np.array([.03,.55,1.,.86,.46,.02])*asp; cv=r.uniform(-.1,.55,n)[:,None]; fo=r.uniform(.15,.55,n)[:,None]; V=[]
    for u,w in zip(U,wv): c=P+d*L*(u+.06)-up*L*cv*u*u*.55; V+=[c-sd*L*w+up*L*w*fo,c,c+sd*L*w+up*L*w*fo]
    V=np.stack(V,1); F=np.array([[i*3+j,i*3+j+1,i*3+j+4,i*3+j+3] for i in range(5) for j in(0,1)]); B.add(V.reshape(-1,3),(np.arange(n)[:,None,None]*18+F[None]).reshape(-1,4),dry=np.repeat(r.random(n),18),u=1.,lf=np.repeat(r.random(n),18))
def tree(seed,leafm,barkm,H=6.,kind='oak',nleaf=26000,size=.10,real=False):
    r=np.random.default_rng(seed); W=Bag(); tw=[]
    def grow(p,d,L,R,lv):
        n=7 if lv<2 else 5; P=[p]; dd=d
        for i in range(n): dd=nrm(dd+r.normal(0,.16+.05*lv,3)+np.array([0,0,.10 if lv else .05])); P.append(P[-1]+dd*L/n)
        P=np.array(P); v,f=tube(P,np.linspace(R,R*.55,n+1),[9,6,4,3][min(lv,3)]); W.add(v,f)
        if lv==3: tw.append(P); return
        nc=[8,6,5][lv]
        for i in range(nc):
            q=(.45 if lv==0 else .25)+(.55 if lv==0 else .75)*(i+r.random())/nc; k=min(int(q*n),n-1); T=nrm(P[k+1]-P[k]); a=i*2.4+r.normal(0,.4); o=nrm(np.cross(T,[math.cos(a),math.sin(a),.3])); ang=r.uniform(.65,1.15); grow(P[k]+(P[k+1]-P[k])*(q*n-k),nrm(T*math.cos(ang)+o*math.sin(ang)),L*r.uniform(.55,.85)*(1.05 if lv==0 else .8),R*.55*(1-q*.35),lv+1)
        if lv: tw.append(P[-3:])
    grow(np.zeros(3),nrm(np.array([r.normal(0,.12),r.normal(0,.12),1.])),H*.48,H*.032,0); w=W.obj(f'wood{seed}',barkm); B=Bag(); wts=np.array([1. if len(p)>3 else .35 for p in tw]); b=r.choice(len(tw),nleaf,p=wts/wts.sum()); q=r.random(nleaf)**.7; P=np.array([tw[i][min(int(x*(len(tw[i])-1)),len(tw[i])-2)]+(tw[i][min(int(x*(len(tw[i])-1)),len(tw[i])-2)+1]-tw[i][min(int(x*(len(tw[i])-1)),len(tw[i])-2)])*((x*(len(tw[i])-1))%1) for i,x in zip(b,q)]); 
    if real: ax=P-np.array([P[:,0].mean(),P[:,1].mean(),0])*[1,1,0]; D=nrm(nrm(ax*[1,1,0])*.7+r.normal(0,.6,P.shape)+[0,0,-.15]); P+=np.clip(r.normal(size=P.shape)*.085,-.16,.16); realleaves(B,r,P,D,size)      # every leaf sits on a twig
    else: P+=r.normal(size=P.shape)*.030*H*r.random(nleaf)[:,None]; leaves(B,r,P,size)
    l=B.obj(f'leaf{seed}',leafm); return join(w,l,f'tree{seed}')
def join(a,b,name):
    """two meshes, two materials, one object"""
    ma,mb=a.data,b.data; A=lambda m:(lambda v:(m.vertices.foreach_get('co',v),v.reshape(-1,3))[1])(np.empty(len(m.vertices)*3,np.float32)); F=lambda m:(lambda l:(m.loops.foreach_get('vertex_index',l),l.reshape(-1,4))[1])(np.empty(len(m.loops),np.int32)); va,vb=A(ma),A(mb); fa,fb=F(ma),F(mb); at={}
    for k in('dry','u','lf'): x=np.empty(len(vb),np.float32); mb.attributes[k].data.foreach_get('value',x); at[k]=np.r_[np.full(len(va),.5,np.float32),x]
    return obj(name,np.r_[va,vb],[fa,fb+len(va)],attrs=at,link=False,mats=[ma.materials[0],mb.materials[0]],mi=np.r_[np.zeros(len(fa)),np.ones(len(fb))])
def juniper(seed,leafm,barkm,H=4.,n=5200):
    r=np.random.default_rng(seed); w=Bag(); v,f=tube(np.array([[0,0,0],[.05,0,H*.3],[0,.04,H*.8]]),[H*.03,H*.02,H*.006],7); w.add(v,f); q=r.beta(1.15,1.7,n); a=r.uniform(0,2*math.pi,n); prof=np.interp(q,[0,.12,.3,.7,1],[.55,.95,1,.80,.22])*H*.30*r.uniform(.85,1.1); lump=1+.62*pn(np.cos(a)*1.6,np.sin(a)*1.6,q*H*.9,seed)+.30*pn(np.cos(a)*4,np.sin(a)*4,q*H*2.2,seed+2); rad=prof*lump*r.uniform(.55,1.,n)**.5; P=np.stack([rad*np.cos(a),rad*np.sin(a),.08*H+q*H*.92],-1); m=9; o=np.stack([np.cos(a),np.sin(a),.9+0*a],-1); d=nrm(np.repeat(o,m,0)+r.normal(0,.45,(n*m,3))); p=np.repeat(P,m,0)+d*r.uniform(0,.09,(n*m,1)); L=r.uniform(.05,.12,(n*m,1))*H/4; sd=nrm(np.cross(d,r.normal(size=d.shape)))*L*.13; V=np.stack([p-sd*.6,p+sd,p+d*L,p-sd],1).reshape(-1,3); B=Bag(); B.add(V,np.arange(len(V)).reshape(-1,4),dry=np.repeat(r.random(n*m)*.6,4),u=1.,lf=np.repeat(r.random(n),m*4)); return join(w.obj(f'jw{seed}',barkm),B.obj(f'jl{seed}',leafm),f'jun{seed}')
def shrub(seed,leafm,barkm,R=.8,n=5200,size=.035):
    r=np.random.default_rng(seed); w=Bag(); P=[]
    for i in range(26):
        a=r.uniform(0,6.28); e=r.uniform(.35,1.4); d=np.array([math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)]); k=np.linspace(0,1,7)[:,None]; L=R*r.uniform(.65,1.1); c=d*k*L+np.cumsum(r.normal(0,.018,(7,3)),0)*R; v,f=tube(c,np.linspace(.012,.002,7)*R,4); w.add(v,f); m=n//26; x=r.uniform(.3,1,m)*6; j=np.minimum(x.astype(int),5); P.append(c[j]+(c[j+1]-c[j])*(x-j)[:,None]+r.normal(0,.09*R,(m,3)))
    P=np.concatenate(P); P[:,2]=np.abs(P[:,2]); B=Bag(); leaves(B,r,P,size); return join(w.obj(f'sw{seed}',barkm),B.obj(f'sl{seed}',leafm),f'shrub{seed}')
