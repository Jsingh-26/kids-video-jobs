"""Round 2 painted maps (run once, ~40 s): straw flecks, earthquake cracks (tile + one map for the window wall), hand-painted jug."""
import numpy as np, cv2, os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tex'); R=np.random.default_rng(11)
def lowf(h,w,s,seed,o=3):
    r=np.random.default_rng(seed); a=0;t=0
    for k in range(o):
        n=r.random((max(2,int(h/s*2**k))+3,max(2,int(w/s*2**k))+3)).astype(np.float32); a=a+cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC)*.5**k; t+=.5**k
    return a/t
# ---- straw: tile 2 m, 2048 px (1 px ~ 1 mm). R = pale straw lying in the face, G = dark slots where straw fell out
N=2048; st=np.zeros((N,N),np.float32); sl=np.zeros((N,N),np.float32)
for k in range(5200):
    c=R.random(2)*N; a=R.uniform(0,np.pi); L=R.gamma(4,7); d=np.array([np.cos(a),np.sin(a)])*L/2; b=R.normal(0,L*.025,2); T=st if k%3 else sl; v=float(R.uniform(.45,1)); w=1 if R.random()<.6 else 2
    for dx in(-N,0,N):
        for dy in(-N,0,N):
            p=np.array([c-d,c+b,c+d])+[dx,dy]
            if (p.max(0)<0).any() or (p.min(0)>N).any(): continue
            cv2.polylines(T,[np.int32(p*8)],False,v,w,cv2.LINE_AA,3)
cv2.imwrite(f'{OUT}/straw.png',(np.clip(np.stack([st*0,sl,st],-1),0,1)*255).astype(np.uint8))
# ---- cracks: B<-height step, G<-pale chipped edge, R<-gap
def crackmap(h,w,px,paths,name,wrap=False):
    """paths: list of (x,y,angle,length m,width mm). px = metres per pixel"""
    gap=np.zeros((h,w),np.float32); near=np.full((h,w),9e9,np.float32); side=np.zeros((h,w),np.float32); amp=np.zeros((h,w),np.float32); chip=np.zeros((h,w),np.float32); r=np.random.default_rng(5); q=list(paths); yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    while q:
        x,y,a,L,W=q.pop(0); n=int(L/.018); P=[(x,y)]; a0=a; j=0.
        for i in range(n):
            j=.72*j+r.normal(0,.36); a_=a0+j+(.55 if (i//r.integers(5,11))%2 else -.35)*(.6); P.append((P[-1][0]+.018*np.cos(a_),P[-1][1]+.018*np.sin(a_)))
            if W>1.2 and r.random()<.05: q.append((P[-1][0],P[-1][1],a_+r.choice([-1,1])*r.uniform(.5,1.1),L*r.uniform(.12,.38),W*r.uniform(.25,.5)))
        P=np.array(P)/px; T=np.linspace(0,1,len(P)); wd=W*(1-T)**.7*(1+.8*np.interp(T*len(P),np.arange(len(P)),r.normal(0,.35,len(P))))*.001/px
        for i in range(len(P)-1):
            for ox in((-w,0,w) if wrap else(0,)):
                for oy in((-h,0,h) if wrap else(0,)):
                    p0=P[i]+[ox,oy];p1=P[i+1]+[ox,oy]
                    if max(p0[0],p1[0])<-60 or min(p0[0],p1[0])>w+60 or max(p0[1],p1[1])<-60 or min(p0[1],p1[1])>h+60: continue
                    ww=max(.35,wd[i]); m=int(.10/px)+3; x0,x1=int(max(0,min(p0[0],p1[0])-m)),int(min(w,max(p0[0],p1[0])+m)); y0,y1=int(max(0,min(p0[1],p1[1])-m)),int(min(h,max(p0[1],p1[1])+m))
                    if x1<=x0 or y1<=y0: continue
                    X=xx[y0:y1,x0:x1]-p0[0];Y=yy[y0:y1,x0:x1]-p0[1]; d=p1-p0; l=np.hypot(*d)+1e-6; d=d/l; t=np.clip(X*d[0]+Y*d[1],0,l); dx=X-t*d[0];dy=Y-t*d[1]; D=np.hypot(dx,dy); sg=np.sign(X*d[1]-Y*d[0])
                    g_=np.clip(ww/2+.5-D,0,1)*min(1.,.45+ww*.5); gap[y0:y1,x0:x1]=np.maximum(gap[y0:y1,x0:x1],g_)
                    k=D<near[y0:y1,x0:x1]; near[y0:y1,x0:x1][k]=D[k]; side[y0:y1,x0:x1][k]=sg[k]; amp[y0:y1,x0:x1][k]=(1-T[i])*min(1,W/4)
                    if r.random()<.16*min(1,W/3):
                        c=p0+r.normal(0,1.2,2)*ww; e=(r.uniform(.003,.013)/px,r.uniform(.002,.007)/px); cv2.ellipse(chip,(int(c[0]*8),int(c[1]*8)),(int(e[0]*8),int(e[1]*8)),float(np.degrees(np.arctan2(d[1],d[0]))+r.normal(0,25)),0,360,1.,-1,cv2.LINE_AA,3)
    hs=side*amp*np.exp(-near*px/.045); nz=lowf(h,w,14,8,3); edge=np.clip(1.6-near*px/.0035,0,1)*(amp>0)*np.clip((nz-.42)*6,0,1); pale=np.maximum(edge*.8,cv2.GaussianBlur(chip,(0,0),.7)*np.clip((nz-.25)*5,0,1)); pale=pale*(1-gap)
    cv2.imwrite(f'{OUT}/{name}.png',(np.clip(np.stack([.5+.5*hs-.0*gap,pale,gap],-1),0,1)*255).astype(np.uint8))
# window wall seen from inside: x 0..3.9 (world x = -1.95..1.95), y 0..3.1 (z 5.8 .. 2.7). cracks run from the opening corners, stepping along the stone core
PX=.0015; c=lambda x,z:((x+1.95),(5.8-z))
crackmap(int(3.1/PX),int(3.9/PX),PX,[(*c(-1.02,4.80),-2.35,1.15,3.6),(*c(1.02,4.80),-.62,1.0,4.2),(*c(1.03,3.55),.95,.95,4.6),(*c(-1.05,3.56),2.35,1.0,3.4),(*c(-.35,5.05),-1.45,.7,2.4),(*c(-1.92,4.25),.35,.5,1.6),(*c(.42,3.48),1.75,.7,2.0)],'crack_win')
P=[(R.random()*4,R.random()*4,R.choice([.8,2.3,-.75,-2.2,1.5])+R.normal(0,.15),R.uniform(1.,2.6),R.uniform(3,9)) for _ in range(9)]
crackmap(2048,2048,4/2048,P,'crack_tile',True)
# ---- jug: u = angle 0..1, v = height 0..1 from the top of the picture down. R = slip thickness, brushed
W,H=4096,2048; T=np.zeros((H,W),np.float32); r=np.random.default_rng(3); sx=W/1.02; sy=H/1.   # belly circumference ~ .68 m, height .3 m: 1 px = .17 mm x .15 mm
def stroke(P,w0,w1,load=1.,k=9,spread=1.):
    """one brush pull: k hairs side by side, each runs dry at its own point"""
    P=np.array(P,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    if 2<len(P)<9: from scipy.interpolate import PchipInterpolator as PI; q_=np.linspace(0,s[-1],40); P=np.stack([PI(s,P[:,0])(q_),PI(s,P[:,1])(q_)],1); s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    n=max(8,int(s[-1]/5)); t=np.linspace(0,s[-1],n); C=np.stack([np.interp(t,s,P[:,0]),np.interp(t,s,P[:,1])],1); C+=cv2.GaussianBlur(r.normal(0,1,(n,2)).astype(np.float32),(1,0*2+31),9)*6
    d=np.gradient(C,axis=0); d/=np.hypot(*d.T)[:,None]+1e-6; nn=np.stack([-d[:,1],d[:,0]],1); u=t/s[-1]; w=(w0*(1-u)+w1*u)*(1+.22*np.interp(u*12,np.arange(13),r.normal(0,1,13)))*np.clip(u*14+.35,0,1)*np.clip((1-u)*9+.15,0,1)
    for i in range(k):
        o=(i/(k-1)-.5)*spread if k>1 else 0; dry=r.uniform(.55,1.5)*load; v=r.uniform(.62,1.); th=max(1,int(w.mean()/k*1.9)); q=C+nn*(o*w)[:,None]
        for j in range(n-1):
            a=v*np.clip((dry-u[j])*3.5+.25,.12,1); 
            for ox in(-W,0,W):
                p0=q[j]+[ox,0];p1=q[j+1]+[ox,0]
                if max(p0[0],p1[0])<0 or min(p0[0],p1[0])>W: continue
                L=T[int(max(0,min(p0[1],p1[1])-th-2)):int(max(p0[1],p1[1])+th+3),int(max(0,min(p0[0],p1[0])-th-2)):int(max(p0[0],p1[0])+th+3)]
                if not L.size: continue
                M=np.zeros_like(L); of=np.array([int(max(0,min(p0[0],p1[0])-th-2)),int(max(0,min(p0[1],p1[1])-th-2))]); cv2.line(M,tuple(np.int32((p0-of)*8)),tuple(np.int32((p1-of)*8)),float(a),th,cv2.LINE_AA,3); np.maximum(L,M,out=L)
Y=lambda v:(1-v)*H
def ring(v,w,parts=3):
    x=r.uniform(0,W); 
    for i in range(parts): L=W/parts*1.06; xs=np.linspace(x,x+L,14); y=Y(v)+np.cumsum(r.normal(0,2.4,14))+7*np.sin(np.linspace(0,3,14)+r.uniform(0,6)); stroke(np.c_[xs%(W*9),y],w,w*.75,1.25,10); x+=W/parts
for v,w in((.055,70),(.135,22),(.17,17),(.575,20),(.605,46),(.735,26),(.925,90)): ring(v,w)
# barley sprays between the bands: a stem that leans, ears of short dabs that all start on the stem
for i in range(7):
    x0=(i+.5+r.normal(0,.10))*W/7; lean=r.normal(60,110); top=Y(r.uniform(.455,.545)); bot=Y(.19); t=np.linspace(0,1,9); S_=np.c_[x0+lean*t**1.7+10*np.sin(t*4+i),bot+(top-bot)*t]; stroke(S_,17,9,1.2,5)
    for k,tt in enumerate(np.arange(.42,1.0,.062)):
        p=np.array([np.interp(tt,t,S_[:,0]),np.interp(tt,t,S_[:,1])]); 
        for sd in(-1,1): L=r.uniform(58,86)*(1.25-tt*.5); a=r.normal(.62,.09); stroke([p,p+[sd*L*np.sin(a)*.7,-L*np.cos(a)*.6],p+[sd*L*np.sin(a),-L*np.cos(a)]],24,9,1.3,4)
    for sd,tt,L in((-1,.12,330),(1,.2,290),(r.choice([-1,1]),.3,210)):
        L=L*r.uniform(.7,1.25);tt=tt+r.normal(0,.04)
        p=np.array([np.interp(tt,t,S_[:,0]),np.interp(tt,t,S_[:,1])]); stroke([p,p+[sd*L*.28,-L*.55],p+[sd*L*.62,-L*.72],p+[sd*L*.86,-L*.55]],21,6,1.15,5)
# handle strokes sit at v .45-.9 on the handle: a few dashes come from the rings above. wear: rubbed patches and tiny losses
wear=lowf(H,W,420,6,5); fine=lowf(H,W,18,7,3); T*=np.clip(.45+(wear-.30)*3.2,.25,1); T*=1-np.clip((fine-.66)*9,0,1)*np.clip((wear-.35)*4,0,1)*.8; T=cv2.GaussianBlur(T,(0,0),1.1)
cv2.imwrite(f'{OUT}/jug.png',(np.clip(T,0,1)*255).astype(np.uint8)); print('ok')
