"""Round 3 geometry: lost-plaster field, roof edge of reeds and earth, dust and stones along wall feet, dry tufts, ladder, mud heap, oil lamp."""
import numpy as np, math, geo as g, geo2 as g2
fb=g.fbm
def loss(V,edge,seed,roof,face=0.,amt=0.,corner=.30):
    """signed field, >0 where the plaster has gone: mostly corners, the splashed foot and under the roof"""
    p=np.c_[V[:,0],V[:,1],V[:,2]*1.25]+seed*3.3; n=fb(p,.62,5,seed+5,.55); m=fb(p,.23,2,seed+8); z=V[:,2]
    return np.clip(n-.50+.22*m+amt+corner*np.clip(edge,0,1)*np.clip(.55+1.6*m,0,1)+.17*np.clip(1-z/.45,0,1)+.07*np.clip(1-(roof+.36-z)/.5,0,1),-1,1).astype(np.float32)
def eave(x0,x1,z,seed,face=0.,per=60):
    """cut ends of the reed layer under the earth of the roof, broken away in places"""
    r=np.random.default_rng(seed); n=int((x1-x0)*per); x=r.uniform(x0,x1,n); k=fb(np.c_[x*1.1,x*0+seed,x*0],1.,3,seed)>-.12; x=x[k]; n=len(x); o=r.gamma(2.2,.013,n)
    return g2.sticks(np.c_[x+r.normal(0,.02,n),np.full(n,face+.22),z+r.normal(0,.014,n)],np.c_[x+r.normal(0,.03,n),face-o,z+r.normal(0,.016,n)-o*.25],r.uniform(.0035,.0085,n),seed,5,.01)
def fronts(HS):
    for h in HS:
        nm,(ox,oy,oz),th,w=h[:4]
        if oz<1.: yield nm,ox,oy,th,w
def footdist(q,HS):
    d=np.full(len(q),9.)
    for nm,ox,oy,th,w in fronts(HS):
        c,s=math.cos(th),math.sin(th); a=q-[ox,oy]; lx=a@[c,s]; ly=a@[-s,c]; dx=np.maximum(np.maximum(-lx,lx-w),0); d=np.where(ly<.3,np.minimum(d,np.hypot(dx,np.maximum(-ly,0))),d)
    return d
def footpoints(HS,box,per,scale,seed):
    r=np.random.default_rng(seed); P=[]
    for nm,ox,oy,th,w in fronts(HS):
        n=int(w*per); x=r.uniform(-.1,w+.1,n); y=-.02-r.gamma(1.2,scale,n); c,s=math.cos(th),math.sin(th); P.append(np.c_[ox+c*x-s*y,oy+s*x+c*y])
    P=np.concatenate(P); return P[(P[:,0]>box[0])&(P[:,0]<box[1])&(P[:,1]>box[2])&(P[:,1]<box[3])]
def tufts(P,z,seed,h=.16,n=26):
    """dry grass, each tuft a fan of thin blades"""
    r=np.random.default_rng(seed); m=len(P); sz=np.repeat(r.uniform(.5,1.4,m),n); b=np.repeat(np.c_[P,z],n,0); a=r.uniform(0,6.28,m*n); t=r.gamma(2.,.16,m*n); L=h*sz*r.uniform(.5,1.1,m*n)
    return g2.sticks(b+np.c_[r.normal(0,.012,(m*n,2)),np.full(m*n,-.01)],b+np.c_[L*np.sin(t)*np.cos(a),L*np.sin(t)*np.sin(a),L*np.cos(t)],r.uniform(.0008,.0017,m*n),seed,3,.12)
def ladder(h=2.9,w=.42,seed=1):
    P=[g2.log((0,0,0),(.03,0,h),.055,seed,.1,.15),g2.log((w,0,0),(w-.03,0,h-.08),.052,seed+1,.1,.15)]; r=np.random.default_rng(seed)
    for i,z in enumerate(np.arange(.3,h-.15,.31)): P.append(g2.log((-.05,-.005,z+r.normal(0,.012)),(w+.05,-.005,z+r.normal(0,.012)),.032,seed+5+i,0.,.1,5))
    return g.join(P)
def moundz(q,x,y,R,h,s=0): d=np.hypot(q[:,0]-x,q[:,1]-y)/R; return h*np.clip(1-d**1.5,0,1)*(1+.35*fb(np.c_[q,q[:,0]*0],4.,4,s))
def oillamp(seed=3):
    """small open clay lamp with a pinched spout; returns bowl, oil, wick tip position"""
    V,F,A=g.lathe([(0,0),(.026,0),(.029,.004),(.046,.018),(.050,.028),(.0465,.029),(.042,.019),(.022,.008),(0,.007)],72,.02,seed,60); ca=V[:,0]/np.maximum(np.hypot(V[:,0],V[:,1]),1e-6); f=np.clip(ca,0,1)**5*np.clip((V[:,2]-.008)/.018,0,1); V[:,0]+=.026*f; V[:,1]*=1-.35*f; V[:,2]+=.004*f
    a=np.linspace(0,2*np.pi,40,endpoint=False); d=np.linspace(0,1,8); D,Q=np.meshgrid(d,a,indexing='ij'); O=np.c_[(D*np.cos(Q)).ravel()*.0425,(D*np.sin(Q)).ravel()*.0425,np.full(320,.0205)]
    return (V,F,A),(O,g.grid_faces(8,40,wv=True),{}),(.062,0.,.031)
