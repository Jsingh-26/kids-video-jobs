"""Far islands as real relief, faded by the air."""
import numpy as np, math, bpy
from util import *; from cfg import *; import nz
def headland(L,name):
    """a low dry headland closing the bay on the left, 1.2 to 2.6 km off, and a fainter one behind it"""
    import sky
    for k,(x0,y0,ln,ht,wd,dens) in enumerate(((-1150.,1900.,1050.,62.,300.,.00016),(-2300.,5200.,2300.,150.,800.,.00013))):
        n,m=900,240; u,v=np.meshgrid(np.linspace(-1.,1.12,n),np.linspace(-1.2,1.2,m),indexing='ij'); X=x0+u*ln; Y=y0+v*wd+u*ln*.18; P=np.stack([X,Y,0*X],-1); crest=np.clip(1-((u+.35)/1.35)**2,0,1)**.7*np.where(u>.35,np.clip(1-(u-.35)/.68,0,1)**.55,1); w=1+.22*nz.fbm(P,ln*.5,4,seed=21+k); h=ht*crest*np.exp(-np.abs(v/w)**2.6*1.7)*(1+.26*nz.fbm(P,ln*.30,6,.55,seed=31+k))-ht*.14*np.clip(1-nz.ridge(P,ln*.22,5,.5,seed=41+k),0,1)*crest-3.; cl=np.clip(h/9.,0,1); h=np.where(h>0,h*.72+9*cl**.35*.9,h); Z=h-(X**2+Y**2)/(2*6.371e6*1.16); d=np.hypot(X,Y)
        t=mat('head%d'%k); gm=t.n('NewGeometry',out=None); up=t.sep(gm.outputs['Normal'])[2]; nn=t.noise(t.n('VectorMath',{0:gm.outputs['Position'],'Scale':.02},operation='SCALE'),1.,8,.62); sc_=t.noise(t.n('VectorMath',{0:gm.outputs['Position'],'Scale':.11},operation='SCALE'),1.,5,.7); c=t.mix(t.map(nn,.35,.65),(.25,.205,.155),(.42,.36,.28)); c=t.mix(t.mul(t.map(sc_,.50,.60),t.map(up,.55,.85,.15,.85)),c,(.075,.082,.045)); ve=1-np.exp(-d*dens*L['haze']); t.end(t.n('MixShader',{0:t.attr('veil'),1:t.n('BsdfDiffuse',{'Color':c}),2:t.n('Emission',{'Color':sky.airlight(t,name,gm.outputs['Incoming'])})})); obj('headland',np.stack([X,Y,Z],-1).reshape(-1,3),gridfaces(n,m),t.m,attrs=dict(veil=ve.ravel()))
def far(kind,L,az=0.,D=None,name=None):
    import sky
    RE=6.371e6*1.16
    if kind=='thera':     # before the eruption: a low broken ring of hills about 15 km across, gentle outside, one grey limestone hump to the east, gaps to the west
        D=D or 19000.; n,m=900,700; x,y=np.meshgrid(np.linspace(-9000,9000,n),np.linspace(-9000,9000,m),indexing='ij'); P=np.stack([x,y,0*x],-1); r=np.hypot(x/1.0,y/1.12); a=np.arctan2(y,x); wob=1+.09*nz.fbm(P,9000,3,seed=2); r=r/wob
        ring=np.where(r>4600,np.clip(1-(r-4600)/3300,0,1)**1.25,np.exp(-((4600-r)/420)**2)); A=np.stack([np.cos(a)*3,np.sin(a)*3,0*a],-1); top=235+90*nz.fbm(A,2.4,4,.55,seed=5)
        gap=1-np.exp(-((np.angle(np.exp(1j*(a-math.radians(212))))/.16)**4))-.8*np.exp(-((np.angle(np.exp(1j*(a-math.radians(140))))/.10)**4)); h=ring*np.clip(top,60,480)*np.clip(gap,0,1)
        h+=400*np.exp(-(((x-4700)/1150)**2+((y+2900)/900)**2))+150*np.exp(-(((x-3200)/900)**2+((y-5600)/1100)**2)); h+=190*np.exp(-((np.hypot(x+700,y-300)/1500)**2)); h*=1+.30*nz.fbm(P,1800,5,.55,seed=9); h+=np.where(h>25,-1,0)*np.clip(38*(1-nz.ridge(P,1500,5,.5,seed=3)),0,60)*np.clip(h/200,0,1); h-=6; alb=((.13,.105,.085),(.20,.175,.14)); X=x+D*math.tan(math.radians(az)); Y=y+D; dens=.0000360
    else:                 # Crete from the north, about 60 km off: three great blocks of mountains, 2,400 m, over lower hills
        D=D or 62000.; n,m=1500,260; x,y=np.meshgrid(np.linspace(-62000,62000,n),np.linspace(-9000,15000,m),indexing='ij'); P=np.stack([x,y,0*x],-1); g=lambda c,w,h,yc=5000,wy=6500:h*np.exp(-np.abs((x-c)/w)**1.9-((y-yc)/wy)**2)
        h=g(-46000,12500,2150)+g(-4000,11500,2380)+g(33000,9500,1950)+g(-22000,15000,900)+g(15000,16000,800)+g(56000,12000,1200); rd=nz.ridge(P*np.array([1,1.0,1]),13000,6,.52,seed=4); h=h*(.62+.62*rd)+120*nz.fbm(P,9000,4,seed=8); h*=np.clip((y+8000)/6000,0,1); h-=15; alb=((.17,.15,.125),(.33,.31,.28)); X=x; Y=y+D; dens=.0000215
    Z=h-(X**2+Y**2)/(2*RE); d=np.hypot(X,Y); t=mat('land'); gm=t.n('NewGeometry',out=None); s=t.sep(gm.outputs['Position']); nn=t.noise(t.n('VectorMath',{0:gm.outputs['Position'],'Scale':.0011},operation='SCALE'),1.,8,.62); up=t.sep(gm.outputs['Normal'])[2]
    c=t.mix(t.map(nn,.35,.65),*alb); c=t.mix(t.map(up,.80,.97),(.10,.085,.075) if kind=='thera' else alb[1],c)
    hz=L['haze']; ve=1-np.exp(-d*dens*hz*(.35+1.15*np.exp(-np.clip(h,0,4000)/(420. if kind=='thera' else 900.)))); t.end(t.n('MixShader',{0:t.attr('veil'),1:t.n('BsdfDiffuse',{'Color':c}),2:t.n('Emission',{'Color':sky.airlight(t,name,gm.outputs['Incoming'])})}))
    return obj('land_'+kind,np.stack([X,Y,Z],-1).reshape(-1,3),gridfaces(n,m),t.m,attrs=dict(veil=ve.ravel()))
