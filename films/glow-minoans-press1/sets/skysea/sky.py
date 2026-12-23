"""Sky for any light state: physical atmosphere baked once per sun height, thin real clouds, sun glow and disc, and a slot for a far picture (the ash column) that the sea reflects too."""
import numpy as np, math, bpy, os
from util import *; from cfg import *
def sundir(L): e,a=math.radians(L['el']),math.radians(L['az']); return np.array([math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)])
def bake(name,force=False,res=2048):
    """equirect of the clear sky, view heading = centre"""
    p=os.path.join(BAKED,f'sky_{name}.exr'); L=LIGHTS[name]; key=' '.join(str(L[k]) for k in('el','az','air','aero','oz')); kf=p[:-4]+'.key'
    if os.path.exists(p) and not force and os.path.exists(kf) and open(kf).read()==key: return p
    open(kf,'w').write(key); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; w=bpy.data.worlds.new('w'); sc.world=w; t=NT(w)
    sky=t.n('TexSky',sky_type='MULTIPLE_SCATTERING',sun_disc=False,sun_elevation=math.radians(L['el']),sun_rotation=math.radians(L['az']),altitude=1,air_density=L['air'],aerosol_density=L['aero'],ozone_density=L['oz']); t.end(t.n('Background',{0:sky,1:1.}))
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); sc.camera=o; c.type='PANO'; c.panorama_type='EQUIRECTANGULAR'; o.rotation_euler=(math.pi/2,0,0)
    sc.render.engine='CYCLES'; sc.cycles.samples=4; sc.cycles.use_denoising=False; sc.render.threads_mode='FIXED'; sc.render.threads=2; sc.render.resolution_x,sc.render.resolution_y=res,res//2; sc.render.resolution_percentage=100
    s=sc.render.image_settings; s.file_format='OPEN_EXR'; s.color_depth='16'; s.exr_codec='ZIP'; sc.view_settings.view_transform='Raw'; sc.render.filepath=p; bpy.ops.render.render(write_still=True); return p
def pixels(p):
    im=bpy.data.images.load(p,check_existing=True); w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); return a.reshape(h,w,4)      # bottom row first
def measure(name):
    """light on level ground from the sky alone, mean sky colour, horizon colour"""
    a=pixels(bake(name))[...,:3]; h,w,_=a.shape; el=((np.arange(h)+.5)/h-.5)*math.pi; up=el>0; W=(np.cos(el)*np.sin(el)*up)[:,None]*(math.pi/h)*(2*math.pi/w); E=(a*W[...,None]).sum((0,1)); hz=a[(el>.03)&(el<.12)].mean((0,1)); return E,E/math.pi,hz
LUM=np.array([.2126,.7152,.0722])
def airlight(t,name,incoming):
    """colour of the hazy air in front of something far away: the clear sky just above the horizon in that direction, plus the glow near the sun"""
    L=LIGHTS[name]; E,avg,hz=measure(name); S=sundir(L); x,y,z=t.sep(t.n('VectorMath',{0:incoming,'Scale':-1.},operation='SCALE')); im=bpy.data.images.load(bake(name),check_existing=True); c=t.n('TexEnvironment',{'Vector':t.xyz(y,t.mul(x,-1.),.045)},image=im)
    if L['el']<-1: return c
    sunc=np.array(L['sun'])/np.dot(L['sun'],LUM); Es=L['ratio']*np.dot(E,LUM)/max(math.sin(math.radians(max(L['el'],1.5))),.05)*(.4+.6*float(np.clip((12-L['el'])/12,0,1))); d=t.n('VectorMath',{0:t.xyz(x,y,z),1:tuple(S)},operation='DOT_PRODUCT',out=1); th=t.mul(t.m2('ARCCOSINE',t.m2('MINIMUM',d,.9999999)),57.29578); G=t.add(t.mul(t.m2('EXPONENT',t.mul(th,-1/2.)),.12),t.mul(t.m2('EXPONENT',t.mul(th,-1/7.)),.014)); return t.n('VectorMath',{0:c,1:t.n('VectorMath',{0:tuple(sunc*Es),'Scale':G},operation='SCALE')},operation='ADD')
def world(name,col=None,cum=None,cloud=1.,below=None,bolt=None,flash=0.):
    """col = (exr, az0, az1, el0, el1) in degrees: far picture with alpha"""
    L=LIGHTS[name]; p=bake(name); E,avg,hz=measure(name); S=sundir(L); sc=bpy.context.scene; w=bpy.data.worlds.new('w'); sc.world=w; t=NT(w); g=t.n('TexCoord',out=0); x,y,z=t.sep(g); zc=t.m2('MAXIMUM',z,.0025)
    im=bpy.data.images.load(p,check_existing=True); sky=t.n('TexEnvironment',{'Vector':t.xyz(y,t.mul(x,-1.),t.m2('MAXIMUM',z,.0075))},image=im,interpolation='Cubic')
    sunc=np.array(L['sun'])/np.dot(L['sun'],LUM); Es=max(L['ratio'],.0)*np.dot(E,LUM)/max(math.sin(math.radians(max(L['el'],1.5))),.05)      # sun strength facing it
    lowsun=float(np.clip((12-L['el'])/12,0,1)); vec=lambda a:tuple(float(v) for v in a); vs=lambda c,k:t.n('VectorMath',{0:c,'Scale':k},operation='SCALE'); vadd=lambda a,b:t.n('VectorMath',{0:a,1:b},operation='ADD')
    d=t.n('VectorMath',{0:g,1:vec(S)},operation='DOT_PRODUCT',out=1); dp=t.m2('MAXIMUM',d,0.)
    if L.get('zen'):      # deeper blue overhead, whiter air at the horizon
        am,tint,wh=L['zen']; sky=t.mix(t.map(z,.03,.60,0,am),sky,t.mix(1.,sky,tint,blend='MULTIPLY')); hl_=float(np.dot(hz,LUM)); sky=t.mix(t.map(z,.0,.12,wh,0),sky,(hl_*1.02,hl_*1.02,hl_*1.02)) if wh else sky
    # thin high cloud: long combed streaks, broken by a slow patch field, with fine fibre
    k=t.m2('DIVIDE',1.,t.add(zc,.075)); q=t.xyz(t.mul(x,k),t.mul(y,k),0); q=t.n('Mapping',{'Vector':q,'Rotation':(0,0,.62+.4*math.sin(L['az'])),'Scale':(.55,1.30,1),'Location':(1.7+L['el']*.13,.4,0)})
    wp=t.noise(q,.9,3,.5,out=1); q=vadd(q,vs(wp,.75)); a=t.noise(q,1.5,12,.63,.25); b=t.noise(q,.34,3,.5); e=t.noise(q,7.,8,.70,.4)
    c=t.map(t.add(t.add(t.mul(a,.55),t.mul(b,.60)),t.mul(e,.10)),.585,.80); c=t.mul(c,t.map(z,.010,.07)); c=t.mul(c,t.map(z,.25,.8,1,.45)); c=t.mul(c,L['cl']*cloud)
    base=avg*1.1+sunc*Es*.085; glowc=sunc*Es*.16; hot=sunc*Es*.75
    if L['el']<0: base=avg*.8+hz*.25; glowc=hz*np.array([1.5,.75,.6]); hot=glowc*1.6
    lit=t.mix(t.m2('POWER',dp,5.),vec(base),vec(base+glowc)); lit=t.mix(t.m2('POWER',dp,42.),lit,vec(base+glowc+hot)); lit=t.mix(t.map(c,.35,1.,0,.45),lit,vec(base*.75+glowc*.25)); den=t.mul(t.m2('POWER',c,.8),.74); col_=t.mix(den,sky,lit)
    if L['el']<0:      # the last light: an amber to rose band low down on the sun side, rose all round
        hl=float(np.dot(hz,LUM)); eld=t.mul(t.m2('MAXIMUM',z,0),57.29578); hx=t.m2('POWER',t.map(t.n('VectorMath',{0:t.n('VectorMath',{0:t.xyz(x,y,0)},operation='NORMALIZE'),1:(S[0]/math.hypot(S[0],S[1]),S[1]/math.hypot(S[0],S[1]),0)},operation='DOT_PRODUCT',out=1),-1,1,0,1,smooth=False),5.); e_=lambda s,k:t.mul(t.m2('EXPONENT',t.mul(eld,-1/s)),k)
        b0,b1,b2,b3,rc=L.get('band',(2.6,1.7,4.2,.60,(1.15,.42,.50))); col_=vadd(col_,vs((1.9*hl,.72*hl,.22*hl),t.mul(e_(b0,b1),hx))); col_=vadd(col_,vs(tuple(v*hl for v in rc),t.mul(e_(b2,b3),t.add(.22,t.mul(hx,.78)))))
    # haze glow round the sun and, for the camera, the disc
    if L['el']>-1:
        th=t.mul(t.m2('ARCCOSINE',t.m2('MINIMUM',d,.9999999)),57.29578); ex=lambda s,k:t.mul(t.m2('EXPONENT',t.mul(th,-1/s)),k); G=t.add(t.add(ex(.20,34.),ex(.75,1.5)),t.add(ex(2.4,.13),ex(8.,.016))); k_=Es*(.4+.6*lowsun); col_=vadd(col_,vs(vec(sunc*k_),G))
        disc=t.mul(t.mul(t.map(th,.10,.27,1,0),t.n('LightPath')),t.m2('SUBTRACT',1,den)); col_=vadd(col_,vs(vec(sunc*Es*60),disc)) if 'disc' not in L else col_
    for pic in (col,):
        if not pic: continue
        f,a0,a1,e0,e1=pic; im2=bpy.data.images.load(f,check_existing=True); im2.colorspace_settings.name='Linear Rec.709'; im2.alpha_mode='PREMUL'; az=t.mul(t.m2('ARCTAN2',x,y),57.29578); el=t.mul(t.m2('ARCSINE',t.m2('MINIMUM',z,.99999)),57.29578); u=t.map(az,a0,a1,0,1,smooth=False); v=t.map(el,e0,e1,0,1,smooth=False)
        tx=t.n('TexImage',{'Vector':t.xyz(u,v,0)},out=None,image=im2,interpolation='Linear',extension='CLIP'); col_=vadd(vs(col_,t.m2('SUBTRACT',1.,tx.outputs[1])),vs(tx.outputs[0],t.mul(tx.outputs[1],1.)))
    if bolt and flash>0:      # lightning is added light, on its own layer
        f,a0,a1,e0,e1=bolt; im3=bpy.data.images.load(f,check_existing=True); im3.colorspace_settings.name='Linear Rec.709'; az=t.mul(t.m2('ARCTAN2',x,y),57.29578); el=t.mul(t.m2('ARCSINE',t.m2('MINIMUM',z,.99999)),57.29578); tx=t.n('TexImage',{'Vector':t.xyz(t.map(az,a0,a1,0,1,smooth=False),t.map(el,e0,e1,0,1,smooth=False),0)},image=im3,interpolation='Linear',extension='CLIP'); col_=vadd(col_,vs(tx,float(flash)))
    if L.get('murk'):      # ash in the air between: the whole view goes khaki, most of all low down; the sun is a dull disc
        m0,mc,mk=L['murk']; al=float(np.dot(avg,LUM)); mc=np.array(mc)/np.dot(mc,LUM)*al*mk; col_=t.mix(1.,col_,(1.02,.84,.60),blend='MULTIPLY'); am=t.m2('MINIMUM',.93,t.add(t.mul(t.m2('POWER',dp,10.),.38),t.add(m0*.45,t.mul(t.m2('EXPONENT',t.mul(t.m2('MAXIMUM',z,0),-1/.20)),m0*.65)))); dg=t.m2('POWER',dp,18.); col_=t.mix(am,col_,t.mix(t.mul(dg,.8),vec(mc),vec(mc*np.array([2.1,1.45,.90]))))
    if L.get('disc'):
        dc=np.array(L['disc'][:3])/np.dot(L['disc'][:3],LUM)*float(np.dot(avg,LUM))*L['disc'][3]; thc=t.mul(t.m2('ARCCOSINE',t.m2('MINIMUM',d,.9999999)),57.29578); col_=vadd(col_,vs(vec(dc),t.add(t.mul(t.map(thc,.24,.33,1,0),t.n('LightPath')),t.mul(t.m2('EXPONENT',t.mul(thc,-1/1.3)),.10))))
    if L.get('blue'):      # what the water mirrors away from the sun is pushed toward the blue of the high sky
        col_=t.mix(t.mul(t.n('LightPath',out='Is Glossy Ray'),t.m2('SUBTRACT',1.,t.m2('POWER',dp,14.))),col_,t.mix(1.,col_,L['blue'],blend='MULTIPLY'))
    if below is not None: col_=t.mix(t.map(z,-.01,.0),vec(below),col_)
    if Es>0:
        l=bpy.data.lights.new('sun','SUN'); l.energy=float(Es*np.dot(sunc,LUM)); l.color=vec(sunc/sunc.max()); l.energy=float(Es*sunc.max()); l.angle=math.radians(.56); lo=bpy.data.objects.new('sun',l); sc.collection.objects.link(lo); lo.rotation_euler=Vector(-S).to_track_quat('-Z','Y').to_euler()
    t.end(t.n('Background',{0:col_,1:1.})); w.cycles.sampling_method='MANUAL'; w.cycles.sample_map_resolution=2048
    return dict(E=E,avg=avg,hz=hz,Es=Es,sunc=sunc,S=S)
