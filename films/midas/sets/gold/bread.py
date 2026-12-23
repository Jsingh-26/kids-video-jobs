"""Low hearth bread as a real solid: distance field on a voxel grid, bubbles cut out of it, torn open, then polygonised (surface nets). Metres, base at z=0."""
import numpy as np, math, os
from scipy.ndimage import zoom, map_coordinates
from scipy.spatial import cKDTree
from util import *; import things, mats
from gold import Gild, gild
def nets(F,org,h):
    """smooth quad mesh of F=0 (inside negative)"""
    S=F<0; c=np.zeros(tuple(n-1 for n in F.shape),np.uint8)
    for i in(0,1):
        for j in(0,1):
            for k in(0,1): c+=S[i:F.shape[0]-1+i,j:F.shape[1]-1+j,k:F.shape[2]-1+k]
    I=np.stack(np.nonzero((c>0)&(c<8)),1); del c; P=np.zeros((len(I),3),np.float32); C=np.zeros(len(I),np.float32); cor=[(i,j,k) for i in(0,1) for j in(0,1) for k in(0,1)]; val={q:F[I[:,0]+q[0],I[:,1]+q[1],I[:,2]+q[2]] for q in cor}
    for q in cor:
        for ax in range(3):
            if q[ax]: continue
            r=list(q); r[ax]=1; a,b=val[q],val[tuple(r)]; m=(a<0)!=(b<0); t=np.where(m,a/np.where(m,a-b,1),0); e=np.tile(np.array(q,np.float32),(len(I),1)); e[:,ax]+=t; P+=e*m[:,None]; C+=m
    V=(I+P/C[:,None])*h+org; idx=np.full(tuple(n-1 for n in F.shape),-1,np.int32); idx[I[:,0],I[:,1],I[:,2]]=np.arange(len(I)); fs=[]
    for ax in range(3):
        a=[slice(1,-1)]*3; b=[slice(1,-1)]*3; a[ax]=slice(0,-1); b[ax]=slice(1,None); s0,s1=S[tuple(a)],S[tuple(b)]; E=np.stack(np.nonzero(s0!=s1),1); sg=s0[E[:,0],E[:,1],E[:,2]]; o=np.ones(3,int); o[ax]=0; E=E+o; u,v=(ax+1)%3,(ax+2)%3; du=np.zeros(3,int); du[u]=1; dv=np.zeros(3,int); dv[v]=1
        q=np.stack([idx[tuple((E-x).T)] for x in(du+dv,dv,0*du,du)],1); q[~sg]=q[~sg][:,::-1]; fs.append(q)
    return V.astype(np.float32),np.concatenate(fs)
def samp(A,V,org,h): return map_coordinates(A,((V-org)/h).T,order=1,mode='nearest')
def solid(shape,box,h,seed,tears,**k):
    """cached when MIDAS_CACHE names a folder (building takes 20-60 s)"""
    d=os.environ.get('MIDAS_CACHE'); 
    if not d: return _solid(shape,box,h,seed,tears,**k)
    import hashlib; g=np.random.default_rng(0).uniform(-.05,.05,(64,3)); f=os.path.join(d,hashlib.md5((repr((np.round(shape(g),5).tolist(),np.array(box).tolist(),h,seed,[(list(np.array(a,float)),b,c) for a,b,c in tears],sorted(k.items())))+open(__file__).read().split('# BUILDCODE')[1]).encode()).hexdigest()+'.npz')
    if os.path.exists(f): z=dict(np.load(f)); return z.pop('V'),z.pop('F'),z
    V,F,A=_solid(shape,box,h,seed,tears,**k); os.makedirs(d,exist_ok=True); np.savez(f,V=V,F=F,**A); return V,F,A
# BUILDCODE
def _solid(shape,box,h,seed,tears,cells=(26,520,5200),crust=.0022,score=(),crack=1.,rough=1.):
    """shape(p)->implicit value; tears: list of (normal, offset, roughness amplitude). returns V,F,attrs"""
    lo,hi=np.array(box[0],float),np.array(box[1],float); k=4; H=h*k; n=np.ceil((hi-lo)/H).astype(int)+1; ax=[lo[i]+np.arange(n[i])*H for i in range(3)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3); rng=np.random.default_rng(seed)
    f=shape(G).reshape(n); g=np.sqrt(sum(x*x for x in np.gradient(f,H))); d=(f/np.maximum(g,1e-3)).astype(np.float32); d=np.clip(d,-.03,.03); T=np.full(tuple(n),-1.,np.float32)
    for nn,of,am in tears: nn=np.array(nn,float)/np.linalg.norm(nn); t=G@nn-of+am*(noise3(G,22,seed+1,2)+.5*noise3(G,75,seed+2,3)); T=np.maximum(T,t.reshape(n).astype(np.float32))
    m=(n-1)*k+1; up=lambda A,o: zoom(A,m/np.array(A.shape),order=o,output=np.float32,mode='nearest',grid_mode=False); D=up(d,3); T=up(T,1)
    # crust detail only in a thin shell
    I=np.nonzero(np.abs(D)<.0042); p=np.stack(I,1)*h+lo; dd=D[I]; r=.0011*rough*noise3(p,38,seed+3,3)+.00042*rough*noise3(p,170,seed+4,3); hh=np.zeros(len(p),np.float32); upz=sst(p[:,2]-lo[2],.012,.024)
    for x,y,a,L,wd,de in score:                       # shallow cuts that opened in the heat: low torn floor, thin dark lips
        c,s=math.cos(a),math.sin(a); l=(p[:,0]-x)*c+(p[:,1]-y)*s; e=-(p[:,0]-x)*s+(p[:,1]-y)*c+.0035*noise3(p,26,seed+7,2)+.0012*noise3(p,110,seed+8,2); w=wd*np.sqrt(np.clip(1-(l/L)**2,0,1))*(1+.35*noise3(p,30,seed+9))+1e-6; q=np.abs(e)/w; r+=upz*de*np.exp(-q**4)*np.minimum(w/wd,1)*(1+.35*noise3(p,140,seed+10,3)); lip=np.exp(-((q-1.45)/.33)**2)*np.minimum(w/wd,1)*upz; r-=.0014*lip*(1+.7*noise3(p,60,seed+11)); hh=np.maximum(hh,lip); hh-=.8*np.exp(-q**4)*upz*np.minimum(w/wd,1)
    if crack:                                         # the skin splits into plates as it cools; only in places
        C=rng.uniform(lo,hi,(int(np.prod(hi-lo)*9e4)+12,3)); pw=p+np.stack([noise3(p,60,seed+12+i,3) for i in range(3)],1)*.0042; q,_=cKDTree(C).query(pw,k=2); e=q[:,1]-q[:,0]; mk=sst(noise3(p,16,seed+15,2),-.05,.45); wd=.0008+.0012*mk; cr=np.exp(-(e/wd)**2)*mk; r+=.0024*cr*crack; hh-=.5*cr; hh+=.35*np.exp(-((e-.0035)/.002)**2)*mk
    D[I]=dd+r; Hc=np.zeros(D.shape,np.float16); Hc[I]=hh; F=np.maximum(D,T) if tears else D.copy()
    # bubbles near the tear, stretched, irregular, at three sizes
    if tears:
        J=np.nonzero((T>-.0062)&(T<.0003)&(D<-crust)); 
        if len(J[0]):
            for cnt,r0,r1,pw in((cells[0],.0021,.0046,.7),(cells[1],.0009,.0021,.6),(cells[2],.00045,.0009,1.)):
                pick=rng.integers(0,len(J[0]),cnt)
                for i in pick:
                    c=np.array([J[0][i],J[1][i],J[2][i]]); R=(r0+(r1-r0)*rng.random()**(1/pw)); R=min(R,max(-D[tuple(c)]-crust*.6,.0004)*1.05); 
                    A=np.linalg.qr(rng.normal(size=(3,3)))[0]; s=np.array([rng.uniform(1.2,2.1),rng.uniform(.8,1.1),rng.uniform(.6,.95)]); K=(A/ s)@A.T/R; e=int(R*s[0]/h*1.15)+2; a=np.maximum(c-e,0); b=np.minimum(c+e+1,D.shape); sl=tuple(slice(x,y) for x,y in zip(a,b)); q=np.stack(np.meshgrid(*[(np.arange(x,y)-z)*h for x,y,z in zip(a,b,c)],indexing='ij'),-1)@K; rr=np.sqrt((q*q).sum(-1)); w=q@rng.normal(0,1.6,3)+rng.uniform(0,6); w2=q@rng.normal(0,2.6,3)+rng.uniform(0,6); np.maximum(F[sl],((1+.16*np.sin(w)+.11*np.sin(w2))-rr)*R*.8,out=F[sl])
    F[:,:,0]=1; F[0]=1; F[-1]=1; F[:,0]=1; F[:,-1]=1; F[:,:,-1]=1; V,Q=nets(F,lo.astype(np.float32),h); dv=samp(D,V,lo,h); tv=samp(T,V,lo,h); hv=samp(Hc.astype(np.float32),V,lo,h)
    return V,Q,dict(crumb=sst(-dv,crust*.45,crust*1.25)*(1 if tears else 0),depth=np.clip(-dv/.01,0,1),hole=sst(-tv,.0004,.0055) if tears else 0*dv,h=np.clip(.45+.45*hv,0,1))
# BUILDCODE
def material(G):
    n=mat('hearthbread'); p=mats.P(n); cr=n.attr('crumb'); h=n.attr('h'); hol=n.attr('hole'); dp=n.attr('depth'); geo=n.t.nodes.new('ShaderNodeNewGeometry'); nz=n.sep(geo.outputs['Normal'])[2]; pt=geo.outputs['Pointiness']
    a=n.noise(p,17,5,.62); b=n.noise(p,75,6,.68); f=n.noise(p,420,5,.7); z=n.sep(p)[2]
    t=n.add(n.add(n.mul(a,.75),n.mul(b,.42)),n.add(n.mul(h,.62),n.mul(n.m2('SUBTRACT',pt,.5),2.2)))
    c=n.mix(n.map(t,.52,.82),(.41,.262,.140,1),(.255,.135,.062,1)); c=n.mix(n.map(t,.80,1.0),c,(.105,.046,.022,1)); c=n.mix(n.map(t,.98,1.18),c,(.030,.014,.008,1)); c=n.mix(n.mul(n.map(n.add(h,n.mul(n.m2('SUBTRACT',b,.5),.7)),.56,.80),.88),c,(.040,.018,.010,1)); c=n.mix(n.mul(n.map(f,.52,.70),.45),c,(.50,.33,.18,1)); c=n.mix(n.map(z,.012,.002,0,.6),c,(.12,.055,.026,1))
    fl=n.add(n.add(n.mul(n.noise(p,24,5,.66),.62),n.mul(n.noise(p,190,5,.75),.42)),n.add(n.mul(h,-.30),n.mul(nz,.16))); flour=n.mul(n.map(fl,.47,.66),n.map(nz,-.1,.5)); flour=n.mul(flour,n.map(n.noise(p,1500,3,.7),.32,.60,.35,1)); c=n.mix(n.mul(flour,.80),c,(.70,.62,.50,1))
    k=n.mix(n.map(n.noise(p,48,4,.6),.3,.7),(.70,.455,.265,1),(.82,.59,.37,1)); k=n.mix(n.mul(hol,.40),k,(.62,.355,.175,1)); bran=n.map(n.vor(p,620,'F1'),.10,.22,1,0); bran=n.mul(bran,n.map(n.white(n.vor(p,620,'F1',out='Position')),.86,.88)); k=n.mix(n.mul(bran,.60),k,(.24,.115,.045,1)); k=n.mix(n.map(dp,.42,.16,0,.75),k,(.36,.185,.075,1)); c=n.mix(cr,c,k)
    fine=n.add(n.mul(n.noise(p,1300,5,.75),.00050),n.mul(n.noise(p,420,5,.7),.00062)); cell=n.add(n.mul(n.vor(p,1050,'SMOOTH_F1'),-.00060),n.mul(n.vor(n.vmap(p,(1,2,3)),2300,'F1'),-.00022)); H=n.add(n.mul(fine,n.m2('SUBTRACT',1,cr)),n.mul(n.add(cell,n.mul(n.noise(p,900,4,.7),.0004)),cr))
    s=mats.pbsdf(n,Base_Color=c,Roughness=n.mix(cr,n.xyz(n.map(f,.3,.7,.66,.86,False)),(.62,.62,.62,1)),Normal=n.bump(H,1.),Subsurface_Weight=n.mul(n.map(cr,.85,1.),n.mul(n.map(dp,.2,.5),.42)),Subsurface_Radius=(.0016,.0014,.0010),Subsurface_Scale=.55,Specular_IOR_Level=n.mul(n.add(.35,n.mul(cr,.25)),1.))
    return gild(n,s,G,n.add(n.mul(H,.42),n.mul(b,.0006)),hammer=n.mul(n.m2('SUBTRACT',1,cr),.40),dirt=n.add(n.add(.20,n.mul(hol,.55)),n.map(t,.85,1.15,0,.40)),rough=n.add(.0,n.mul(cr,.05)),flat=(.36,.21,.10))
TEAR=np.array([-.60,-.78,.10])
def loafshape(p):
    w=np.stack([noise3(p,9,201+i,2) for i in range(3)],1)*.0075+np.stack([noise3(p,27,205+i) for i in range(3)],1)*.0022; q=p+w*[1,1,.55]; rho=np.sqrt((q[:,0]/.116)**2+(q[:,1]/.099)**2); z=q[:,2]-.017; return (rho**2.5+(np.abs(z)/np.where(z>0,.044,.0185))**2.2)**(1/2.3)-1
def loaf(at,yaw,g,q=1.,few=False):
    V,F,A=solid(loafshape,((-.128,-.112,-.004),(.128,.112,.068)),.00043/q,5,[(TEAR,.0745,.0052)],cells=(20,430,3000),score=((.012,.004,.32,.092,.0052,.0062),(.004,.006,1.78,.080,.0046,.0056)))
    w=things.place(V-[0,0,.0012],at,yaw); touch=things.place([[.088,-.052,.050]],at,yaw)[0]; G=Gild('loaf',touch,things.reach(w,touch),g); M=material(G); obj('loaf',w,F,M,attrs=A)
    def ch(p): w=np.stack([noise3(p,20,221+i,2) for i in range(3)],1)*.006; q=p+w; return (np.sqrt((q[:,0]/.046)**2+(q[:,1]/.034)**2)**2.2+(np.abs(q[:,2]-.016)/.021)**2.2)**(1/2.2)-1
    V,F,A=solid(ch,((-.054,-.042,-.006),(.054,.042,.042)),.00040/q,31,[((-.15,-.80,.42),.0050,.0050),((-.9,.1,.15),.030,.004)],cells=(8,170,1300)); V[:,2]-=np.percentile(V[:,2],.5)
    obj('chunk',things.seat(things.place(things.place(V,[-.128,-.112,0],-.42),at,yaw),-.0010),F,M,attrs=A)
    var=[]
    for s in range(6):
        e=np.random.default_rng(s).uniform(.7,1.2,3)*[.0062,.0050,.0036]; V,F,A=solid(lambda p: np.sqrt((((p+np.stack([noise3(p,190,240+s+9*i,3) for i in range(3)],1)*.0040)/e)**2).sum(1))-1,(-e*1.5,e*1.5),.00030/q,40+s,[((.3,.4,.8),.0004,.0016)],cells=(0,10,120),crust=.0004 if s%3 else .0012,crack=0,rough=.6); var.append((V,F,A))
    rng=np.random.default_rng(9); B=Bag(); u,f=things.ball(16,11)
    for k in range(330):
        e=rng.exponential(.036)+.002; th=rng.uniform(0,6.3); x,y=-.085+e*math.cos(th)*1.5,-.118+e*math.sin(th)*.75
        if math.hypot(x/1.1,y)<.102 or y>.03 or (few and (k%46 not in(3,11,19,27,38))): continue
        R=rot(tuple(rng.normal(size=3)),rng.uniform(0,6))
        if k<46: V,F,A=var[k%6]; v=V@R.T*rng.uniform(.25,.85)**1.2; a=dict(A,depth=.5,crumb=np.maximum(A['crumb'],.75 if k%4 else 0.),h=A['h']*.6); ff=F
        else: s=.0004+.0017*rng.power(.4)*rng.uniform(.4,1); v=u*s*[1,rng.uniform(.55,1),rng.uniform(.4,.8)]; v=v*(1+.62*noise3(u*.9+k*3.1,1.9,31,3))[:,None]; v=v@R.T; ff=f; a=dict(crumb=float(rng.random()<.8),h=rng.uniform(.2,.7),hole=rng.uniform(0,.5),depth=.5)
        B.add(things.seat(things.place(v+[x,y,0],at,yaw),-.0002),ff,**a)
    B.make('crumbs',M); return G
