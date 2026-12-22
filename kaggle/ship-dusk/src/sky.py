"""Dusk sky: physical atmosphere, sun disc, thin cloud lit from the sun side, and a hazy coast."""
import numpy as np, math, bpy, os
from util import *; from cfg import *
SUN_E=7.0; FILL=1.5
STR=.12
def haze(t):
    """what the air itself looks like at the horizon in the direction you look, for fading far water into the sky"""
    I=t.n('NewGeometry',out=None).outputs['Incoming']; x,y,_=t.sep(I); x,y=t.mul(x,-1.),t.mul(y,-1.); im=bpy.data.images.load(os.path.abspath('sky_bake.exr'),check_existing=True); c=t.n('TexEnvironment',{'Vector':t.xyz(y,t.mul(x,-1.),.0025)},image=im,interpolation='Cubic')
    d=t.n('VectorMath',{0:t.xyz(x,y,.0025),1:tuple(SUN)},operation='DOT_PRODUCT',out=1); return t.n('Emission',{'Color':t.n('VectorMath',{0:c,1:t.n('VectorMath',{0:(1.,.56,.24),'Scale':aureole(t,d)},operation='SCALE')},operation='ADD'),'Strength':STR})
def aureole(t,d): th=t.mul(t.m2('ARCCOSINE',t.m2('MINIMUM',d,.9999999)),57.29578); return t.add(t.mul(t.m2('EXPONENT',t.mul(th,-1/.75)),200.),t.add(t.mul(t.m2('EXPONENT',t.mul(th,-1/1.7)),24.),t.mul(t.m2('EXPONENT',t.mul(th,-1/6.)),2.6)))
def world(strength=STR):
    sc=bpy.context.scene; w=bpy.data.worlds.new('w'); sc.world=w; t=NT(w); g=t.n('TexCoord',out=0); x,y,z=t.sep(g); zc=t.m2('MAXIMUM',z,.0025); dirv=t.xyz(x,y,zc)
    im=bpy.data.images.load(os.path.abspath('sky_bake.exr'),check_existing=True); sky=t.n('TexEnvironment',{'Vector':t.xyz(y,t.mul(x,-1.),zc)},image=im,interpolation='Cubic')
    # cloud sheet on a plane high above; stretched streaks
    k=t.m2('DIVIDE',1.,t.add(zc,.075)); p=t.xyz(t.mul(x,k),t.mul(y,k),0); p=t.n('Mapping',{'Vector':p,'Rotation':(0,0,.62),'Scale':(.62,1.25,1),'Location':(1.7,.4,0)})
    wp=t.noise(p,.9,3,.5,out=1); p=t.n('VectorMath',{0:p,1:t.n('VectorMath',{0:wp,'Scale':.75},operation='SCALE')},operation='ADD')
    a=t.noise(p,1.5,12,.63,.25); b=t.noise(p,.34,3,.5); e=t.noise(p,7.,8,.70,.4); c=t.map(t.add(t.add(t.mul(a,.55),t.mul(b,.60)),t.mul(e,.10)),.585,.80); c=t.mul(c,t.map(z,.010,.07)); c=t.mul(c,t.map(z,.25,.8,1,.45))
    d=t.n('VectorMath',{0:g,1:tuple(SUN)},operation='DOT_PRODUCT',out=1); near=t.m2('POWER',t.m2('MAXIMUM',d,0.),42.); mid=t.m2('POWER',t.m2('MAXIMUM',d,0.),5.)
    lit=t.mix(mid,(1.1,1.0,1.25),(17.,6.2,2.6)); lit=t.mix(near,lit,(95.,42.,13.)); lit=t.mix(t.map(c,.35,1.,0,.62),lit,(4.4,3.0,3.1)); den=t.mul(t.m2('POWER',c,.8),.74); col=t.mix(den,sky,t.n('VectorMath',{0:lit,'Scale':1.0},operation='SCALE'))
    back=t.map(y,.25,-.55,0.,1.); col=t.mix(back,col,t.n('VectorMath',{0:col,1:(FILL*1.35,FILL*1.02,FILL*.74)},operation='MULTIPLY'))   # a sunlit bank of cloud behind the camera
    glow=aureole(t,d); col=t.n('VectorMath',{0:col,1:t.n('VectorMath',{0:(1.,.56,.24),'Scale':glow},operation='SCALE')},operation='ADD')   # haze scatters light round the sun
    # the disc you see; the light itself is a sun lamp of the same size
    disc=t.map(d,math.cos(math.radians(.31)),math.cos(math.radians(.235)),0,1); cam=t.n('LightPath'); disc=t.mul(t.mul(disc,cam),t.m2('SUBTRACT',1,den)); col=t.mix(disc,col,t.n('CombineColor',{0:2600.,1:1250.,2:430.})) if False else t.n('VectorMath',{0:col,1:t.n('VectorMath',{0:(1500.,800.,300.),'Scale':disc},operation='SCALE')},operation='ADD')
    L=bpy.data.lights.new('sun','SUN'); L.energy=SUN_E; L.color=(1.,.52,.20); L.angle=math.radians(.56); lo=bpy.data.objects.new('sun',L); sc.collection.objects.link(lo); lo.rotation_euler=Vector(-SUN).to_track_quat('-Z','Y').to_euler()
    bg=t.n('Background',{0:col,1:strength}); t.end(bg); w.cycles.sampling_method='MANUAL'; w.cycles.sample_map_resolution=4096
def coast():
    r=np.random.default_rng(11); n=900; az=np.radians(np.linspace(-24,13,n)); 
    for k,(D,hmax,seed,dens) in enumerate(((13500,420,3,.80),(9800,230,9,.62))):
        q=np.linspace(0,1,n); h=np.zeros(n); rr=np.random.default_rng(seed)
        for o in range(1,9): fr=2.1*1.9**o*.5; h+=np.interp(q*fr,np.arange(0,fr+2),rr.normal(size=len(np.arange(0,fr+2))))/1.75**o
        env=np.interp(np.degrees(az),[-24,-14,-7,-2.5,1.5,13],[1,1,.75,.32,0,0] if k==0 else [1,.8,.25,0,0,0]); h=hmax*1.5*np.clip(.55+.42*h,0.02,2)*env; drop=-(D**2)/(2*6.371e6*1.16)
        X=D*np.sin(az);Y=D*np.cos(az); low=CAMH-D*math.sqrt(2*CAMH/(6.371e6*1.16)); P=np.stack([np.stack([X,Y,np.full(n,low)],-1),np.stack([X,Y,np.maximum(drop+h,low)],-1)],1)   # nothing below the horizon: it would show as a dark line through the haze
        t=mat(f'coast{k}'); a=t.n('BsdfDiffuse',{'Color':(.045,.04,.045)}); t.end(t.n('MixShader',{0:dens,1:a,2:t.n('BsdfTransparent',{'Color':(1,1,1,1)})})); obj(f'coast{k}',P.reshape(-1,3),gridfaces(n,2),t.m)
