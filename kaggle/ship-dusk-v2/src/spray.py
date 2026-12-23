"""Water thrown up where the stem cuts in: torn sheets, clumps and mist on ballistic paths, tied to how hard the bow digs."""
import numpy as np, math, bpy
from util import *; from cfg import *; import sea
G=9.81
class Spray:
    def __init__(s,mo,F):
        r=np.random.default_rng(5); P0=[];VV=[];T=[];R=[]
        for k in range(-40,(NF+4)*2):           # every half frame: a few fingers of water, each a stream of drops that keep together
            f=k/2; yaw,kick=F.kick(max(f,1)); c,q=math.cos(yaw),math.sin(yaw); fw=FWD*c+PORT*q; po=PORT*c-FWD*q; h=max(kick-.62,0); gust=.35+1.3*max(0,math.sin(k*.21)*math.sin(k*.083+1))
            for _ in range(r.poisson(2.6*h**1.3*gust+.3*h)):
                n=int(r.integers(60,260)*(.5+h)); back=min(r.exponential(.45),2.4)-.05; sd=1 if r.random()<.5 else -1; a=sea.SB-back; hw=float(np.interp(a,sea._s,sea._hw))+.06
                E=(.55+.75*r.random())*kick**1.1*math.exp(-back/2.2); up=E*1.75; out=E*(1.3+.9*r.random()); fo=E*r.normal(.35,.35); w=r.random(n); tr=r.normal(size=(n,3))*.24*E*(.4+w[:,None]); along=r.normal(0,.16,n)
                p=SHIP0+(a+along)[:,None]*fw+sd*(hw+.05*r.random(n))[:,None]*po; m=.35+.65*w**.6      # slow drops at the root, fast ones at the tip: a sheet that stretches
                P0.append(np.c_[p,.10+.16*r.random(n)+.18*(kick-.6)]); VV.append(np.c_[(sd*out*m+tr[:,0])[:,None]*po+(fo*m+tr[:,1])[:,None]*fw,up*m+tr[:,2]]); T.append(np.full(n,f)+r.random(n)*.5); R.append(np.clip(np.exp(r.normal(math.log(.0044),.50,n)),.0018,.0105))
            n=r.poisson(70*h**1.6*gust)        # mist off the crest, taken by the wind
            if n: back=r.exponential(.9,n); sd=np.where(r.random(n)<.5,1,-1); a=sea.SB-back; hw=np.interp(a,sea._s,sea._hw)+.05; P0.append(np.c_[SHIP0+a[:,None]*fw+(sd*hw)[:,None]*po,.2+.25*r.random(n)]); VV.append(np.c_[(sd*(.4+1.2*r.random(n)))[:,None]*po+r.normal(.2,.5,n)[:,None]*fw,(.5+1.1*r.random(n))*kick]); T.append(np.full(n,f)+r.random(n)*.5); R.append(np.full(n,.0021))
        s.P0,s.V,s.T,s.R=(np.concatenate(a) for a in(P0,VV,T,R)); s.dr=1.5/(s.R/.004)**.8; t=mat('drops'); w=(.92,.93,.94); s.m=t.end(t.n('MixShader',{0:.55,1:t.n('BsdfDiffuse',{'Color':w}),2:t.n('BsdfTranslucent',{'Color':t.n('VectorMath',{0:w,'Scale':t.mul(sea.forward(t),.6)},operation='SCALE')})})); s.o=None; s.oct=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]],float); s.of=np.array([[0,2,4],[2,1,4],[1,3,4],[3,0,4],[2,0,5],[1,2,5],[3,1,5],[0,3,5]])
        s.wind=np.array([math.cos(WIND),math.sin(WIND),0])*4.5-np.array([V[0],V[1],0])*0
        print('drops',len(s.T),flush=True)
    def set(s,f):
        a=(f-s.T)/FPS; ok=(a>0)&(a<1.4); a=a[ok][:,None]; k=s.dr[ok][:,None]*.5; e=np.exp(-k*a); v0=s.V[ok]; vt=np.array([0,0,-G])/k+s.wind*np.clip(.0036/s.R[ok][:,None],.1,1); p=s.P0[ok]+vt*a+(v0-vt)*(1-e)/k; v=vt+(v0-vt)*e; keep=p[:,2]>-.30; p,v,r=p[keep],v[keep],s.R[ok][keep]
        if s.o: bpy.data.objects.remove(s.o); s.o=None
        if len(p)==0: return
        V_=(p[:,None]+s.oct[None]*r[:,None,None]).reshape(-1,3); s.o=obj('spray',V_,(s.of[None]+np.arange(len(p))[:,None,None]*6).reshape(-1,3),s.m,attrs={'velocity':np.repeat(v,6,0)})
