"""Water thrown up where the stem cuts in: a few thousand drops on ballistic paths, tied to how hard the bow digs."""
import numpy as np, math, bpy
from util import *; from cfg import *; import sea
G=9.81
class Spray:
    def __init__(s,mo,F):
        r=np.random.default_rng(5); s.p=[]; P0=[];VV=[];T=[];R=[]
        for k in range(-30,(NF+4)*2):           # emit every half frame
            f=k/2; yaw,kick=F.kick(int(max(f,1))); n=r.poisson(70*max(kick-.45,0)**1.6)
            if n==0: continue
            back=r.exponential(.55,n)*1.0-.05; sd=np.where(r.random(n)<.5,1,-1); a=sea.SB-back; hw=np.interp(a,sea._s,sea._hw)+.05; c,q=math.cos(yaw),math.sin(yaw); fw=FWD*c+PORT*q; po=PORT*c-FWD*q
            p=SHIP0+a[:,None]*fw+(sd*hw)[:,None]*po; z=.12+.12*r.random(n)+.15*(kick-.6); up=(1.2+2.3*r.random(n))*kick**.7*r.random(n)**.8; out=(.5+1.3*r.random(n)); v=(sd*out)[:,None]*po+fw*(r.normal(.25,.5,n))[:,None]
            P0.append(np.c_[p,z]);VV.append(np.c_[v,up]);T.append(np.full(n,f)+r.random(n)*.5);R.append(np.clip(np.exp(r.normal(math.log(.0036),.5,n)),.0018,.020))
        s.P0,s.V,s.T,s.R=(np.concatenate(a) for a in(P0,VV,T,R)); s.dr=2.2/(s.R/.004)**.8; t=mat('drops'); s.m=t.end(t.n('BsdfPrincipled',{'Base Color':(.40,.42,.44),'Roughness':.25,'IOR':1.33,'Transmission Weight':.35})); s.o=None; s.oct=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]],float); s.of=np.array([[0,2,4],[2,1,4],[1,3,4],[3,0,4],[2,0,5],[1,2,5],[3,1,5],[0,3,5]])
    def set(s,f):
        a=(f-s.T)/FPS; ok=(a>0)&(a<1.3); a=a[ok][:,None]; k=s.dr[ok][:,None]*.5; e=np.exp(-k*a); v0=s.V[ok].copy(); g=np.array([0,0,-G]); vt=g/k; p=s.P0[ok]+vt*a+(v0-vt)*(1-e)/k; v=vt+(v0-vt)*e; keep=p[:,2]>-.35; p,v,r=p[keep],v[keep],s.R[ok][keep]
        if s.o: bpy.data.objects.remove(s.o)
        if len(p)==0: s.o=None; return
        w=v.copy(); w[:,:2]-=0; V_=(p[:,None]+s.oct[None]*r[:,None,None]).reshape(-1,3); s.o=obj('spray',V_,(s.of[None]+np.arange(len(p))[:,None,None]*6).reshape(-1,3),s.m,attrs={'velocity':np.repeat(w,6,0)})
