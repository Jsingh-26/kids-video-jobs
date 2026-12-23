"""Physical sky with thin cloud, a sun lamp, and the haze colours that go with them."""
import math, bpy, numpy as np
from mathutils import Vector
from util import *
def sunvec(el,az): e,a=math.radians(el),math.radians(az); return (math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e))
def world(el,az,strength=.12,sun=6.,suncol=(1,.8,.6),ang=.6,aerosol=1.,ozone=1.5,cloud=.5,cth=.56,cscale=1.,lit=(9,6.5,5),shade=(3.,3.,3.6),glow=1.,glowcol=(1,.7,.4),fill=1.,cpow=6.,seed=0.,gnd=(.10,.085,.06),sat=1.,sky_el=None):
    sc=bpy.context.scene; w=bpy.data.worlds.new('w'); sc.world=w; t=NT(w); g=t.n('TexCoord',out=0); x,y,z=t.sep(g); zc=t.m2('MAXIMUM',z,.004); S=sunvec(el,az)
    # the sky texture turns clockwise from +y like our azimuth
    sky=t.n('TexSky',{'Vector':t.xyz(x,y,zc)},sky_type='MULTIPLE_SCATTERING',sun_disc=False,sun_elevation=math.radians(el if sky_el is None else sky_el),sun_rotation=math.radians(az),altitude=200,air_density=1.,aerosol_density=aerosol,ozone_density=ozone); sky=t.n('HueSaturation',{'Saturation':sat,'Color':sky}); d=t.m2('MAXIMUM',t.vm('DOT_PRODUCT',g,S,1),0.)
    k=t.m2('DIVIDE',1.,t.add(zc,.10)); p=t.xyz(t.mul(x,k),t.mul(y,k),seed); p=t.n('Mapping',{'Vector':p,'Rotation':(0,0,.5),'Scale':(.55*cscale,1.1*cscale,1)}); p=t.vm('ADD',p,t.scale(t.noise(p,.9,3,out=1),.7)); a=t.noise(p,1.4,12,.62,.2); b=t.noise(p,.33,3); e=t.noise(p,7.,8,.7); c=t.map(t.add(t.add(t.mul(a,.58),t.mul(b,.55)),t.mul(e,.09)),cth,cth+.22); c=t.mul(c,t.map(z,.015,.12)); den=t.mul(c,cloud); near=t.m2('POWER',d,cpow); cc=t.mix(near,shade,lit); cc=t.mix(t.map(c,.3,1,0,.45),cc,shade); col=t.mix(den,sky,cc)
    th=t.mul(t.m2('ARCCOSINE',t.m2('MINIMUM',d,.99999)),57.2958); gl=t.add(t.mul(t.m2('EXPONENT',t.mul(th,-1/2.2)),30.),t.mul(t.m2('EXPONENT',t.mul(th,-1/9.)),3.)); col=t.vm('ADD',col,t.scale(glowcol,t.mul(gl,glow))); col=t.scale(col,t.map(y,.1,-.6,1.,fill)); col=t.mix(t.map(z,.0,-.05),col,tuple(v*8 for v in gnd))
    t.end(t.n('Background',{0:col,1:strength})); w.cycles.sampling_method='MANUAL'; w.cycles.sample_map_resolution=1024
    L=bpy.data.lights.new('sun','SUN'); L.energy=sun; L.color=suncol; L.angle=math.radians(ang); o=bpy.data.objects.new('sun',L); sc.collection.objects.link(o); o.rotation_euler=Vector([-v for v in S]).to_track_quat('-Z','Y').to_euler(); return S
